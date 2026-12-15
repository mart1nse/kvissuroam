// The car's paint and glass show the place it drives through (Martin, 14 Dec 2026, of the browser demo whose look went
// to Rapla: "noticed also that the car has reflections too. however they are made to update with lower fps than the
// actual world"). Until now every car mirrored the sky alone: one picture of it all round, made once at start
// (createEnvironment in src/world/sky.js) with a dark floor under it. Here that picture is kept up as the car goes: the
// trees, the track and what stands along it, the other cars, as they are seen from the car, a few times a second.
//
// How, and what keeps it light:
//  - A look round from the car: five square pictures of 512 pixels a side (right, left, up, behind, ahead; straight
//    down is the car's own shade, the old dark floor), ONE of them a frame, drawn after the frame itself. Each is the
//    scene drawn once more, small and thinned out (`round` in main.js: every tree as its flat far picture, only the
//    sharp ground near the car, nothing that is only worth drawing from near, no shadow pass of its own), so a look
//    is a few dozen pieces and well under a tenth of the frame's triangles.
//  - Those pictures are marked as the frame's own is in src/look.js (isXRRenderTarget): three.js draws into them with
//    the very programs made ready for the screen. A plain picture would give every material a second program at its
//    first drawing there, a hitch each while somebody drives.
//  - So what is in them is what the screen would show: tone mapped, in the screen's steps. Two more frames turn the
//    five back into light (the screen's curve undone, exactly: three.js's own figures run backwards) and write it
//    into the levels of the environment the materials read, sharp for glass and clear coat, blurred for duller
//    paint: the look round's own smaller copies and a ring of nine reads, where three.js's own way of blurring an
//    environment (hundreds of reads a pixel) is for once at start, not for every sixth frame.
//  - The sky is not drawn in a look round: where nothing was drawn the sky's own picture shows through, with its sun
//    as bright as it was (a sky drawn for the screen has no more light in it than white).
//  - The environment the scene is given never changes hands: it is the one picture `texture` from start to end, of
//    the kind, size and levels three.js makes itself, so no material's program knows the difference; with the
//    reflections off it simply holds the sky's again. Its last level, the one all the scene's soft light comes from
//    (every material's, the ground's and the houses' too), is the sky's own and is never written again.
//  - Six frames a round, so the paint's picture is ten a second at 60 frames (six on a phone): it steps, as the demo's does.
//  - No frame of the round is heavier than the others (15 Dec 2026): the turning to light is done a look at a time in
//    the looks' own frames, beside the environment, and the sixth frame copies it over (`stage` below; ?mirrorspread=0
//    writes every level in the sixth frame as it was).
//    The look is taken from where the car will be when it shows.
// Desktops on the graphics levels with the full shadow only (`applyFx` in main.js); ?reflect=0 without.
import * as THREE from 'three';

const FACES = [0, 1, 2, 4, 5];          // three.js's order: +x, -x, +y, -y, +z, -z; not the one straight down
const ALL = [0, 1, 2, 3, 4, 5];
// For each level written (0 the sharpest; the last is never written): the look round's copy read for it, and the ring
// of reads round each direction (radians). A level stands for the roughness three.js reads it at (1 - sqrt(1 - level /
// last)), whose spread of light is about 0.7 x roughness squared either way, and the copy read is the one whose pixels
// are about that wide. The first two levels are the look round and its half-size copy as they are, no ring: a car's
// clear coat (roughness 0.05) reads between those two, and it is to be as sharp as the picture is (Martin, 14 Dec
// 2026, of the first reflections: "i feel perhaps that there is a matte/blurred element currently to it ... increase
// the clearness of the mirroring to look like more pristine surface").
function levelsFor(size, last) {
  const read = [], ring = [];
  for (let lod = 0; lod < last; lod++) {
    const r = 1 - Math.sqrt(1 - lod / last), spread = lod < 2 ? 0 : 0.7 * r * r;
    ring.push(spread);
    read.push(lod < 2 ? lod : Math.max(lod, Math.min(Math.log2(size), Math.round(Math.log2(spread * 0.8 / (Math.PI / 2 / size))))));
  }
  return { read, ring };
}

const FILTER = /* glsl */ `
varying vec3 vWorldDirection;
uniform samplerCube tWorld;   // the look round as drawn for the screen, with its smaller copies
uniform samplerCube tSky;     // the sky's own environment, its levels blurred already
uniform float uLod;           // the level written
uniform float uRead;          // the look round's copy to read
uniform float uRing;          // the ring of reads (radians; 0: one read)
uniform float uGain;          // light for one of the screen's curve undone (0.6 / exposure, as three.js scales it)
uniform float uOn;            // 0: the sky alone
uniform float uMirror;        // how much of it all the paint is given (1: as much light as is there)
// What was drawn for the screen, back to light. Drawn over nothing, so a colour comes times its own cover; in the
// screen's steps (sRGB); through three.js's tone curve (ACESFilmicToneMapping: its two matrices turned round, its fit
// solved for what went in). A full white would be endless light: held at 0.97, five times a white wall in the sun.
vec3 light(vec4 t) {
  vec3 c = clamp(t.rgb / max(t.a, 0.004), 0.0, 1.0);
  c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
  const mat3 OUT_INV = mat3(0.643038, 0.059269, 0.005962, 0.311187, 0.931436, 0.063929, 0.045775, 0.009295, 0.930118);
  const mat3 IN_INV = mat3(1.764741, -0.147028, -0.036337, -0.675778, 1.160252, -0.162436, -0.088963, -0.013224, 1.198773);
  vec3 y = clamp(OUT_INV * c, 0.0, 0.97);
  vec3 A = 0.983729 * y - 1.0, B = 0.432951 * y - 0.0245786, C = 0.238081 * y + 0.000090537;
  vec3 v = (-B - sqrt(max(B * B - 4.0 * A * C, 0.0))) / (2.0 * A);
  return max(IN_INV * v, 0.0) * uGain;
}
void main() {
  vec3 d = normalize(vWorldDirection);
  vec3 sky = textureLod(tSky, d, uLod).rgb;
  vec4 sum = vec4(0.0);
  float lamp = 0.0;
  if (uOn > 0.5) {
    vec4 t = textureLod(tWorld, d, uRead);
    if (uRing > 0.0) {
      vec3 a = normalize(cross(d, abs(d.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))), b = cross(d, a);
      sum = vec4(light(t) * t.a, t.a) * 0.2;
      for (int i = 0; i < 8; i++) {
        float f = float(i) * 0.7853982 + 0.39;
        vec4 q = textureLod(tWorld, d + (a * cos(f) + b * sin(f)) * uRing, uRead);
        sum += vec4(light(q) * q.a, q.a) * 0.1;
      }
    } else sum = vec4(light(t) * t.a, t.a);
    // (what is a light of its own in the look round, a neon tube or a glowing arrow: brighter than anything
    // lit by an evening sun is, a tube with its halo near white. The picture's cover says so, 0 there and 1 elsewhere, for the standing water,
    // which is to mirror the place without its lamps, src/world/terrain.js; the paint reads the colour alone.)
    vec3 c = clamp(t.rgb / max(t.a, 0.004), 0.0, 1.0);
    float top = max(c.r, max(c.g, c.b)), low = min(c.r, min(c.g, c.b));
    lamp = t.a * smoothstep(0.74, 0.9, top) * smoothstep(0.3, 0.5, low + (top - low) * 1.5);
  }
  gl_FragColor = vec4((sum.rgb + sky * (1.0 - sum.a)) * uMirror, 1.0 - lamp);
}`;

// renderer; sky: the sky's environment as three.js made it at start (createEnvironment); mirror: { value } how strongly
// the paint shows it all (the look's `mirror`, main.js: a car's clear coat gives back a twenty-fifth of what is before
// it, and a wood under an evening sky is not much before it; over 1 the sharp levels are written that much brighter,
// the blurred ones less and less, down to the soft light's own level, which stays as it is). Returns null where the
// sky's picture is not of the kind this builds on (then the scene keeps the sky's).
// rate: looks a frame (1 on desktops, 0.6 on phones: three looks in five frames, nothing drawn in the others).
// spread: the writing down shared out over the round's frames (below); false: all of it in the round's sixth frame.
export function createReflect(renderer, sky, mirror = { value: 1 }, { rate = 1, spread = true } = {}) {
  const levels = sky?.mipmaps?.length || 0, size = levels ? sky.mipmaps[0].width : 0;
  if (!sky?.isPMREMTexture || levels < 3 || !size) return null;
  const last = levels - 1;
  const { read: READ, ring: RING } = levelsFor(size, last);

  // the environment the scene reads: made as three.js makes its own (PMREMGenerator: half floats, linear light, its
  // levels listed and filled by hand), so a material's program is the same for it as for the sky's
  const env = new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false });
  for (let lod = 0; lod <= last; lod++) env.texture.mipmaps.push({ width: size >> lod, height: size >> lod });
  env.texture.name = 'PMREM';
  env.texture.isPMREMTexture = true;

  // the look round: drawn into as the screen is (see the top; its format said outright, or three.js gives the picture
  // one format and writes it in another, src/look.js), its smaller copies made when the last of the five is drawn
  const world = new THREE.WebGLCubeRenderTarget(size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true });
  world.isXRRenderTarget = true;
  world.texture.colorSpace = renderer.outputColorSpace;
  world.texture.internalFormat = 'RGBA8';
  world.texture.mipmapsAutoUpdate = false;
  world.texture.name = 'look round';
  // (both made on the graphics card now, nobody driving, not at the first look)
  renderer.initRenderTarget(world);
  renderer.initRenderTarget(env);
  // The round's light before it shows (Martin's Mac, 15 Dec 2026, the options window's line after each of three laps:
  // "the mirror's six frames 10.7 10.9 10.1 11.2 10.9 25.9 ms", 38.7 by the third lap: the frame that wrote every level
  // of the environment took the graphics card two refreshes and more, every sixth frame, and the screen showed the
  // frame before it twice). A second picture of the environment's kind, never read by a material: each look's own face
  // is turned to light into it in the look's own frame, and the round's sixth frame only copies its two sharp levels
  // over, faces alike, so the paint still changes from one round to the next all at once. The blurred levels are made
  // from the round's smaller copies in the next round's first frames, one a frame (duller paint is a few frames late).
  const stage = spread ? new THREE.WebGLCubeRenderTarget(size, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace, depthBuffer: false }) : null;
  if (stage) {
    for (let lod = 0; lod < 2; lod++) stage.texture.mipmaps.push({ width: size >> lod, height: size >> lod });
    stage.texture.name = 'look round, as light';
    renderer.initRenderTarget(stage);
  }

  // the six ways to look, as three.js turns them for a picture of this kind; `rig` goes with the car, `eye` stays
  // inside the box the levels are written with
  const ways = (near, far) => {
    const c = new THREE.CubeCamera(near, far, null);
    c.coordinateSystem = renderer.coordinateSystem;
    c.updateCoordinateSystem();
    c.matrixAutoUpdate = false;
    return c;
  };
  const rig = ways(0.3, 600), eye = ways(1, 10);
  eye.updateMatrixWorld(true);
  const U = {
    tWorld: { value: world.texture }, tSky: { value: sky }, uLod: { value: 0 }, uRead: { value: 0 }, uRing: { value: 0 },
    uGain: { value: 0.6 / renderer.toneMappingExposure }, uOn: { value: 0 }, uMirror: { value: 1 },
  };
  const box = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 5), new THREE.ShaderMaterial({
    name: 'reflect', uniforms: U, vertexShader: THREE.ShaderChunk.cube_vert, fragmentShader: FILTER,
    side: THREE.BackSide, blending: THREE.NoBlending, depthTest: false, depthWrite: false, toneMapped: false, fog: false,
  }));
  box.frustumCulled = false;

  const clearWas = new THREE.Color();
  // (whatever is drawn here: counted with the frame's own pieces, no shadow pass, the renderer left as it was found)
  function aside(fn) {
    const was = renderer.getRenderTarget(), wasFace = renderer.getActiveCubeFace(), wasMip = renderer.getActiveMipmapLevel();
    const info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate, clear = renderer.autoClear;
    const alphaWas = renderer.getClearAlpha();
    renderer.getClearColor(clearWas);
    info.autoReset = false; renderer.shadowMap.autoUpdate = false;
    try { fn(); } finally {
      info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.autoClear = clear;
      renderer.setClearColor(clearWas, alphaWas);
      renderer.setRenderTarget(was, wasFace, wasMip);
    }
  }
  // one level of the environment written: from the look round over the sky (on), or the sky's own copied. The way
  // straight down is never looked (nothing was ever drawn there, so the sky's dark floor shows through).
  // faces: which of the six; into: the environment itself or the picture kept beside it; read: the look round's copy
  // read (the half-size level beside the environment is made from the look itself, four of its pixels to one: the
  // look round's own smaller copies are only made with its last look).
  function level(lod, on, faces = ALL, into = env, read = READ[lod] ?? 0) {
    const s = size >> lod;
    into.viewport.set(0, 0, s, s); into.scissor.set(0, 0, s, s);
    U.uLod.value = lod; U.uOn.value = on ? 1 : 0;
    U.uRead.value = read; U.uRing.value = RING[lod] ?? 0;
    U.uGain.value = 0.6 / renderer.toneMappingExposure;
    // (all of the look's `mirror` in the two sharp levels, the clear coat's; under half of it in the blurred ones,
    // the paint's own under the coat, or the whole car has a dull shine over it)
    U.uMirror.value = on ? 1 + (mirror.value - 1) * (lod < 2 ? 1 : 0.4 * (1 - lod / last)) : 1;
    renderer.autoClear = false;
    for (const f of faces) { renderer.setRenderTarget(into, f, lod); renderer.render(box, eye.children[f]); }
    into.viewport.set(0, 0, size, size); into.scissor.set(0, 0, size, size);
  }
  // the two sharp levels copied from the picture beside the environment: no drawing, the card moves the pixels
  const gl = renderer.getContext();
  function carry() {
    const from = renderer.properties.get(stage).__webglFramebuffer, to = renderer.properties.get(env).__webglFramebuffer;
    renderer.state.setScissorTest(false);
    for (const f of FACES) for (let lod = 0; lod < 2; lod++) {
      const s = size >> lod;
      renderer.state.bindFramebuffer(gl.READ_FRAMEBUFFER, from[f][lod]);
      renderer.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, to[f][lod]);
      gl.blitFramebuffer(0, 0, s, s, 0, 0, s, s, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    }
  }
  // The way straight down is the sky's dark floor times the look's `mirror`, the same in every round: written when
  // that figure changes, not ten times a second.
  const ONE = ALL.map((f) => [f]), DOWN = [3], SOFT = FACES.length - 1;
  let floorKey = NaN;
  function floorLevels() {
    const key = mirror.value * 1000 + renderer.toneMappingExposure;
    if (key === floorKey) return;
    floorKey = key;
    for (let lod = 0; lod < last; lod++) level(lod, true, DOWN);
  }
  // one of the five pictures of the look round: the scene from the rig, over nothing
  function look(scene, f, copies) {
    const walk = scene.matrixWorldAutoUpdate;
    scene.matrixWorldAutoUpdate = false;          // (everything stands where the frame just drawn put it)
    renderer.autoClear = true;
    renderer.setClearColor(0x000000, 0);
    world.texture.mipmapsAutoUpdate = copies;
    try {
      renderer.setRenderTarget(world, f, 0);
      renderer.render(scene, rig.children[f]);
    } finally { world.texture.mipmapsAutoUpdate = false; scene.matrixWorldAutoUpdate = walk; }
  }

  // at start: the sky's own in every level (and the levels' program made ready, nobody driving)
  let ok = true;
  try { aside(() => { for (let lod = 0; lod <= last; lod++) level(lod, false); }); } catch (err) { console.warn('reflections off:', err); ok = false; }
  if (!ok) { env.dispose(); world.dispose(); return null; }

  // frames a round: the five looks, then all the levels in one go (Martin, 14 Dec 2026 evening, of a faster refresh: "implement
  // 10 on computer ... and 6 on phones": the levels' two goes were folded into one, a round of six frames, 10 a second at 60)
  const ROUND = FACES.length + 1;
  let acc = 0, on = false, holds = false, step = 0, took = 0.12, since = 0, far = 600, rounds = 0, placed = false, waited = 0, did = -1, soft = false;
  const was = new THREE.Vector3(), vel = new THREE.Vector3(), now = new THREE.Vector3();
  const skyAgain = () => { aside(() => { for (let lod = 0; lod < last; lod++) level(lod, false); }); holds = false; soft = false; floorKey = NaN; };
  // a look's frame, the writing down spread: the look's own face as light beside the environment, and one of the
  // round before's blurred levels (they read the look round's smaller copies, which stay that round's until this
  // round's last look)
  function lookStep(scene, f, copies, round) {
    round(rig.children[f], () => look(scene, f, copies));
    if (!stage) return;
    level(0, true, ONE[f], stage, 0);
    level(1, true, ONE[f], stage, 0);
    if (soft) for (let lod = 2 + step; lod < last; lod += SOFT) level(lod, true, FACES);
    if (step === SOFT) soft = false;
  }
  function writeDown() {
    if (!stage) { for (let lod = 0; lod < last; lod++) level(lod, true); return; }
    carry();
    floorLevels();
    soft = true;
  }
  return {
    texture: env.texture,
    // wanted (the graphics level's rungs, applyFx in main.js; not while another's car is watched)
    get on() { return on; }, set on(v) { on = !!v; },
    // does the environment hold something of the place now (not the sky alone)? and the rounds finished
    get holds() { return holds; },
    get rounds() { return rounds; },
    get step() { return step; },
    // the round's step the last frame did (0 to 4 a look, 5 the writing down), -1 when it did none (src/cardframes.js)
    get did() { return did; },
    // looks a frame, as given at the start; 0.5 draws a look every other frame (src/hold.js: a card at its limit)
    get rate() { return rate; }, set rate(v) { rate = v > 0 && v < 1 ? v : 1; if (rate === 1) acc = 0; },
    world, env, stage,
    // Once a frame, after the frame is drawn. at: the car (x, y, z); dt: the frame's seconds; view: how far the frame's
    // camera sees (m); round(camera, draw): the scene made ready for a look from `camera`, draw() called, and put back
    // (main.js's lookRound: the sky's dome and our own car out, the trees flat, the thinning); floor(x, z): the
    // ground's height there, if known (the look is not taken from under it).
    // busy: this frame sent a picture or a model to the graphics card already (the look then waits for the next frame,
    // two at most: a frame's one long thing, as the work queue has it; nobody sees a mirror a frame late).
    frame(scene, at, dt, view, round, floor = null, busy = false) {
      did = -1;
      if (!on) {
        if (holds) skyAgain();
        step = 0; placed = false;
        return;
      }
      // (how fast the car goes over the ground, for where it will be; a car put elsewhere stands still for a frame)
      if (placed && dt > 0.001) {
        const dx = at.x - was.x, dy = at.y - was.y, dz = at.z - was.z;
        if (dx * dx + dy * dy + dz * dz > 30 * 30) vel.set(0, 0, 0); else vel.lerp(now.set(dx / dt, dy / dt, dz / dt), 0.3);
      }
      was.set(at.x, at.y, at.z); placed = true;
      since += dt;
      if (busy && waited < 2) { waited++; return; }
      waited = 0;
      if (rate < 1) { acc += rate; if (acc < 1) return; acc -= 1; }
      if (step < FACES.length) {
        if (step === 0) {
          // (the round begins: it shows from its end to the next one's end, so the look is taken from where the car
          // will be in the middle of that, a round and a half on; a metre over the road, where the doors are)
          const lead = Math.min(0.5, took * 1.5);
          const x = at.x + vel.x * lead, z = at.z + vel.z * lead;
          let y = at.y + 0.9 + vel.y * lead;
          // (not from under a rise ahead; a deck high overhead is not the ground the car is on)
          const g = floor ? floor(x, z) : NaN;
          if (g > y - 0.5 && g < y + 3) y = g + 0.5;
          rig.position.set(x, y, z);
          rig.updateMatrix(); rig.updateMatrixWorld(true);
          if (Math.abs(view - far) > 1) { far = view; for (const c of rig.children) { c.far = far; c.updateProjectionMatrix(); } }
          since = 0;
        }
        const f = FACES[step], copies = step === FACES.length - 1;
        aside(() => lookStep(scene, f, copies, round));
      } else {
        aside(writeDown);
        holds = true;
        rounds++;
        took += (Math.min(0.5, since) - took) * 0.3;
      }
      did = step;
      step = (step + 1) % ROUND;
    },
    dispose() { env.dispose(); world.dispose(); stage?.dispose(); box.geometry.dispose(); box.material.dispose(); },
  };
}

// How much a car mirrors by which way its surface faces (Martin, 14 Dec 2026, with the look round on his computer: "a
// few cars have their side windows not in the perfect shape. perhaps reduce the side windows mirroring to around 75%
// of the roof? also the boot lid on the back is very dull even if light is right from the back of it and lights it
// up. perhaps more mirroring to the backside as this is what is shown the most. still keep one slider to conf the
// overall"). The look's `mirror` stays the one slider; these are shares of it, by the way a surface faces on the car
// itself (its model's own normal: front is -z, up +y, so it goes with the car whichever way it turns):
//  - side: the flanks above the waist that lean in, the side windows (a scan's glass is in its body's picture, so it
//    is told by its lean, not its material): `side` of what the roof gets. A door, upright, keeps all of it.
//  - rear: what faces backwards, the boot lid's face, the tail lamps, the bumper: `rear` times as much, and the rear
//    deck that slopes back half way to it. Light from behind the car then shows on it as it does on the roof from
//    the front (head on, a clear coat gives back a twenty-fifth; at a glance along it, as the roof is seen, most).
// Every MeshPhysicalMaterial reads it (the cars' paint, glass, scans and lamps; the only other is the ponds' water,
// flat, so untouched): lines in three.js's own chunks behind its PHYSICAL define, made before any program is, so
// no material gets a program it would not have had. On pages with the look round only (main.js).
export const CAR_FACING = { side: 0.75, rear: 3, rglass: 8, low: 0.3 };
export function carFacing({ side, rear, rglass, low } = CAR_FACING) {
  const C = THREE.ShaderChunk, f = (v) => v.toFixed(3);
  C.common += '\n#ifdef PHYSICAL\nvarying vec3 vCarN;\nvarying float vCarY;\n#endif\n';
  C.beginnormal_vertex += '\n#ifdef PHYSICAL\nvCarN = objectNormal;\nvCarY = position.y;\n#endif\n';
  C.lights_fragment_maps += /* glsl */ `
#if defined( PHYSICAL ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	{
		vec3 carN = normalize( vCarN );
		float carSide = smoothstep( 0.55, 0.85, abs( carN.x ) ) * smoothstep( 0.04, 0.22, carN.y );
		float carRear = max( smoothstep( 0.15, 0.7, carN.z ), 0.5 * smoothstep( 0.12, 0.4, carN.z ) * step( 0.5, carN.y ) );
		float carGlass = smoothstep( 0.3, 0.5, carN.y ) * smoothstep( 0.22, 0.4, carN.z );
		float carK = mix( 1.0, ${f(side)}, carSide ) * ( 1.0 + ${f(rear - 1)} * carRear ) * ( 1.0 + ${f(rglass - 1)} * carGlass );
		// (the back's bottom 30 cm, the bumper's lower half and the diffuser, much less, fading to all of it above)
		carK *= 1.0 - ${f(1 - low)} * smoothstep( 0.1, 0.5, carN.z ) * ( 1.0 - smoothstep( 0.12, 0.4, vCarY ) );
		radiance *= carK;
		#ifdef USE_CLEARCOAT
			clearcoatRadiance *= carK;
		#endif
	}
#endif
`;
}
