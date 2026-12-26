// The colour of a tree's leaves and bark and the light on them, the same lines for the tree near the car (skin.js) and its far views
// (views.js), so one turns into the other without a change of tone.
//
// A tree near by carries, for each corner of its leaves, how much of the sun reaches it past the rest of the crown from each of four
// sides and from above, and how much of the sky (worked out in tools/trees/crown.py from where its leaves are). The sun's way in the
// tree's own frame picks among them (each side's share is the square of the way's part along it: smooth, and right on each side), so
// a crown is lit on the side the sun is on, dark on the other and inside, however it is turned, with no shadow looked up. And each
// leaf then stands in the sun or in shade by itself: where half of the light comes through, half of the leaves are lit, those turned
// up to it first; further off that softens to their mean.
import * as THREE from 'three';
import { TREE_LOOK } from '../world/realtrees.js';

export const SUN = { value: new THREE.Vector3(0.4, 0.44, -0.8) };          // the way to the sun over the map
// (the look's TREE CONTRAST, TREE COLOUR and TREES IN THE AIR; the first two are 0.6 and 0.8 on the towns' line, chosen for the
// painted trees: these trees are right there, and the sliders go from it)
export const lookOf = () => ({ uSunW: SUN, uCon: TREE_LOOK.uCon, uTSat: TREE_LOOK.uTSat, uTFit: TREE_LOOK.uTFit, uAir: TREE_LOOK.uAir, uAutumn: TREE_LOOK.uAutumn });
const upOf = (kind) => kind.upper || [...kind.bark, 0.45];
export const uniformsOf = (kind) => {
  const v3 = (a) => ({ value: new THREE.Vector3(...a) }), up = upOf(kind);
  return {
    ...lookOf(),
    uLeafA: v3(kind.leaf[0]), uLeafB: v3(kind.leaf[1]), uTurn: { value: new THREE.Vector4(...kind.turn[0], kind.turn[1]) },
    uBarkA: v3(kind.bark[0]), uBarkB: v3(kind.bark[1]), uUpA: { value: new THREE.Vector4(...up[0], up[2]) }, uUpB: v3(up[1]), uDots: v3(kind.dots), uThru: { value: kind.thru },
  };
};
// The same figures for many kinds in one drawing (the far views, views.js): a list, ROWS of four a kind, `full` with them. What stands in
// the program for the uniforms is then a set of plain names, filled by `kindIs(k)` before the first of them is asked for.
const ROWS = 7;
export const figuresOf = (kinds) => new Float32Array(kinds.flatMap((k) => {
  const up = upOf(k), d = k.dots;
  return [...k.leaf[0], k.thru, ...k.leaf[1], k.full, ...k.turn[0], k.turn[1], ...k.bark[0], up[2], ...k.bark[1], d[0], ...up[0], d[1], ...up[1], d[2]];
}));
const KIND_UNIFORMS = 'uniform float uThru; uniform vec3 uLeafA; uniform vec3 uLeafB; uniform vec4 uTurn; uniform vec3 uBarkA; uniform vec3 uBarkB; uniform vec4 uUpA; uniform vec3 uUpB; uniform vec3 uDots;';
const kindList = (n) => `uniform vec4 uKinds[${n * ROWS}]; float uThru; vec3 uLeafA, uLeafB, uBarkA, uBarkB, uUpB, uDots; vec4 uTurn, uUpA;
  float fullOf(int k) { return uKinds[k * ${ROWS} + 1].w; }
  void kindIs(int k) {
    int o = k * ${ROWS}; vec4 a = uKinds[o], b = uKinds[o + 1], c = uKinds[o + 3], d = uKinds[o + 4], e = uKinds[o + 5], f = uKinds[o + 6];
    uLeafA = a.rgb; uThru = a.w; uLeafB = b.rgb; uTurn = uKinds[o + 2]; uBarkA = c.rgb; uBarkB = d.rgb; uUpA = vec4(e.rgb, c.w); uUpB = f.rgb; uDots = vec3(d.w, e.w, f.w);
  }`;
// (a tree's cast of green, by its own number: some yellower, some bluer, some a little darker; Hämeenlinna's woods were one green all through)
export const CAST = 'vec3 castOf(float own) { float hue = fract(own * 7.31); return (0.80 + 0.34 * own) * mix(vec3(1.10, 1.0, 0.72), vec3(0.84, 0.98, 1.10), hue); }';
export const LIGHT_VERT = `
  uniform vec3 uSunW;
  // how much of the sun reaches a corner: the five sides' roots in bytes (la: +x -x +z -z, up), the sun's way in the tree's frame
  float sunShare(vec4 la, float up, vec3 s) {
    vec4 q = la * la; vec3 w = s * s;
    return w.x * (s.x > 0.0 ? q.x : q.y) + w.z * (s.z > 0.0 ? q.z : q.w) + w.y * up * up;
  }
  vec3 sunIn(mat4 m) { return normalize(vec3(dot(normalize(m[0].xyz), uSunW), dot(normalize(m[1].xyz), uSunW), dot(normalize(m[2].xyz), uSunW))); }
  // each tree its own: 0 to 1 by where it stands
  float ownOf(vec3 root) { return fract(sin(dot(floor(root.xz * 4.0), vec2(127.1, 311.7))) * 43758.5453); }
  ${CAST}`;
// (kinds: 0, one kind's figures as uniforms; else that many of them in a list)
export const lightFrag = (kinds = 0) => `
  uniform vec3 uSunW; uniform float uCon; uniform float uTSat; uniform float uTFit; uniform vec3 uAir; uniform float uAutumn;
  ${kinds ? kindList(kinds) : KIND_UNIFORMS}
  float tLeaf, tSun, tSky, tLit;                 // (a leaf or wood; its share of the sun and of the sky; what the sun does to it)
  // tone: 0 to 0.12 wood, dark cracks to pale ridges; 0.2 to 0.8 leaves, old ones to young ones; over 0.9 berries. h: how high in the
  // tree (0 to 1), n: -1 to 1, a slow noise over the crown
  vec3 treeColour(float tone, float h, float own, float n) {
    float t = clamp((tone - 0.2) / 0.6, 0.0, 1.0), b = clamp(tone / 0.12, 0.0, 1.0), up = smoothstep(uUpA.w - 0.16, uUpA.w + 0.16, h + 0.10 * n);
    tLeaf = smoothstep(0.12, 0.20, tone);
    vec3 leaf = mix(uLeafA, uLeafB, t * (0.86 + 0.28 * own));
    // the first leaves turning, in patches, more on one tree than on its neighbour
    float au = uTurn.w * uAutumn * (0.2 + 1.6 * fract(own * 13.7)); leaf = mix(leaf, uTurn.rgb * (0.35 + 0.9 * t), clamp(smoothstep(1.0 - 1.5 * au, 1.25 - 0.9 * au, 0.55 * t + 0.45 * (0.5 + 0.5 * n)), 0.0, 1.0));
    vec3 wood = mix(mix(uBarkA, uBarkB, b), mix(uUpA.rgb, uUpB, b), up);
    vec3 c = mix(mix(wood, leaf, tLeaf), uDots, smoothstep(0.86, 0.92, tone));
    float l = max(dot(c, vec3(0.3, 0.55, 0.15)), 1e-4), k = uCon / 0.6;
    return mix(vec3(l), c, uTSat / 0.8) * (pow(l, k) * pow(0.09, 1.0 - k) / l);
  }
  // rnd: a leaf's own turn to the sky (its tilt, 0.5 level), soft: 0 near to 1 far off (its leaves run together)
  void treeLit(float sun, float sky, float rnd, float soft) {
    tSky = sky;
    float w = mix(0.13, 0.62, soft), at = 1.0 - sun;
    tSun = mix(sun, smoothstep(at - w, at + w, 0.5 + (rnd - 0.5) * 1.55), tLeaf);
    tLit = mix(1.0, 0.62 + 0.76 * rnd, tLeaf * (1.0 - 0.6 * soft));
  }`;
// (in place of three.js's own two: the sun by the share worked out above, not by a normal; the sky by its share)
export const LIGHT_FN = `#include <lights_lambert_pars_fragment>
  #undef RE_Direct
  #define RE_Direct RE_Direct_Tree
  vec3 tThru = vec3(0.0);
  void RE_Direct_Tree(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight) {
    float toSun = dot(geometryNormal, directLight.direction);
    float face = mix(saturate(toSun), 0.42 + 0.30 * toSun, tLeaf);
    vec3 sun = directLight.color * tSun;
    reflectedLight.directDiffuse += sun * face * tLit * BRDF_Lambert(material.diffuseColor);
    // the light that comes through the leaves: seen against the sun, greener and more golden than what they throw back
    float against = saturate(-dot(geometryViewDir, directLight.direction));
    vec3 c = material.diffuseColor; float l = max(dot(c, vec3(0.3, 0.55, 0.15)), 1e-3);
    tThru = sun * tLeaf * uThru * (0.10 + 0.85 * against * against * against) * BRDF_Lambert(pow(c / l, vec3(1.35)) * vec3(1.12, 1.0, 0.55) * l * 1.5);
    reflectedLight.directDiffuse += tThru;
  }`;
export const LIGHT_END = `#include <lights_fragment_end>
  // (a crown throws light about among its own leaves: its shaded side is a deep green, never black)
  reflectedLight.indirectDiffuse *= mix(tSky, 0.42 + 1.32 * tSky, tLeaf);`;
// (TREES IN THE AIR: a little of the haze's own colour before every crown but the nearest)
export const LIGHT_FOG = `#ifdef USE_FOG
    gl_FragColor.rgb = mix(gl_FragColor.rgb, uAir, uTFit * 0.6 * smoothstep(6.0, 90.0, vFogDepth));
  #endif
  #include <fog_fragment>`;
