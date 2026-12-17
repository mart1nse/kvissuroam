// Low clouds over the trees (Martin, 16 Dec 2026, with pictures of cloud hanging along wooded hillsides over a road:
// "is it possible to add lower clouds too, which would work along with the fog shadows? lower clouds also should be
// uneven if possible and also still on different heights a bit (lowest even reaching some trees?), and also with
// different see throughness ... perhaps a slider for the amount"). One field of drifting noise over the ground, read
// in two places with the same lines: three.js's own fog lines, for what stands in front of a surface (so a cloud
// sits before a hill or round a treetop, and the fog shadows and their rays fall in it, being the fog's own colour),
// and the sky's program, for what stands before the sky. No picture, no program added, nothing drawn.
// LOW: x the amount (LOW CLOUDS), y the floor over the ground (CLOUD HEIGHT, m), z how thick (m), w how see-through
// they may be (CLOUD SEE-THROUGH: 0 all alike, 1 some patches a quarter as dense).
// LOW_AT: x the wind's clock (s), y the ground's height under the camera, eased slowly so the layer does not ride the
// hills with the car, z 1 where the surfaces draw them too (a computer's; a phone has the sky's alone), w the amount of
// the higher layer over them (HIGH CLOUDS; he, an hour on: "more fluffy and go more up? so i could add them both to
// between trees and then higher up too").
export const LOW = { x: 0, y: 24, z: 40, w: 0.6 };
export const LOW_AT = { x: 0, y: 0, z: 0, w: 0 };
// LOW_COL: the clouds' colour before the surfaces, the haze's own before the look's fdark darkens it (a cloud in
// front of a dark wood stands pale, as the haze far off does), set where the fog's colour is (fogPut in main.js)
export const LOW_COL = { x: 0.9, y: 0.6, z: 0.75 };
// LOW_SAT: the clouds' colour from grey (0) through as it was (1) to more coloured (the look's `lowsat`, CLOUD COLOUR;
// he, 16 Dec 2026: "perhaps give an option to slide the saturation amount"), for the sky's clouds; the surfaces' take
// it through LOW_COL
export const LOW_SAT = { value: 1 };

export const LOW_GLSL = /* glsl */ `
  uniform vec4 lowCloud;
  uniform vec4 lowAt;
  uniform vec3 lowCol;
  float lcHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
  float lcNoise( vec2 p ) {
    vec2 i = floor( p ), f = fract( p );
    f = f * f * ( 3.0 - 2.0 * f );
    return mix( mix( lcHash( i ), lcHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( lcHash( i + vec2( 0.0, 1.0 ) ), lcHash( i + vec2( 1.0, 1.0 ) ), f.x ), f.y );
  }
  // how dense the cloud is at a place (xz in the world, y over the eased ground): a cover of three sizes of noise
  // (about 170, 65 and 25 m), a floor that wanders from a seventh of CLOUD HEIGHT (never under it less 26 m; into the treetops, a third of
  // the land) to 1.4 times it, a top that follows the cover, soft at both, and in some broad patches a cloud that is
  // mostly air. Fluffy: billows of some 12 and 5 m that lean with the height (a 2D noise read along a slant, so a
  // puff has a body without a 3D noise), with the cover's edge and the tops broken up by them.
  float lcPuff( vec3 p, float t ) {
    vec2 b = p.xz * 0.08 + vec2( p.y * 0.11, - p.y * 0.07 ) + t * vec2( 0.03, 0.01 );
    return 0.65 * lcNoise( b ) + 0.35 * lcNoise( b * 2.4 + vec2( 5.3, 1.9 ) );
  }
  float lcDensity( vec3 p ) {
    float t = lowAt.x;
    vec2 q = p.xz * 0.006 + t * vec2( 0.011, 0.004 );
    q += 0.35 * vec2( sin( q.y * 1.7 + t * 0.02 ), cos( q.x * 1.3 - t * 0.017 ) );
    float n = 0.58 * lcNoise( q ) + 0.29 * lcNoise( q * 2.6 + vec2( 3.1, 7.7 ) - t * vec2( 0.006, 0.0 ) ) + 0.13 * lcNoise( q * 6.9 + vec2( 1.7, 4.4 ) );
    if ( n < 0.36 ) return 0.0;
    float pf = lcPuff( p, t );
    float cover = smoothstep( 0.48, 0.57, n + 0.22 * ( pf - 0.5 ) );
    if ( cover <= 0.0 ) return 0.0;
    float w = lcNoise( q * 0.55 + vec2( 9.2, 2.6 ) );
    float lo = max( lowCloud.y * mix( 0.15, 1.4, smoothstep( 0.22, 0.78, w ) ), lowCloud.y - 26.0 ), hi = lo + lowCloud.z * ( 0.35 + 0.9 * n ) * ( 0.7 + 0.6 * pf );
    float y = p.y - lowAt.y;
    // (a soft floor of some 13 m: a hard one seen edge on from a road climbing to it read as a thin line)
    float v = smoothstep( lo - 3.0, lo + 10.0, y ) * ( 1.0 - smoothstep( hi - 8.0, hi, y ) );
    float clear = mix( 1.0, 0.25 + 0.75 * smoothstep( 0.25, 0.7, lcNoise( q * 1.6 + vec2( 4.4, 8.1 ) ) ), lowCloud.w );
    return cover * v * clear * ( 0.45 + 1.1 * smoothstep( 0.3, 0.75, pf ) );
  }
  // the higher layer: heaps of cloud some 3 to 6 times CLOUD HEIGHT up, fewer and broader, of their own cover
  float lcHigh( vec3 p ) {
    float t = lowAt.x;
    vec2 q = p.xz * 0.0045 + t * vec2( 0.009, 0.005 ) + vec2( 17.3, 5.1 );
    float n = 0.6 * lcNoise( q ) + 0.4 * lcNoise( q * 2.7 + vec2( 2.2, 6.6 ) );
    if ( n < 0.4 ) return 0.0;
    float pf = lcPuff( p * 0.6, t );
    float cover = smoothstep( 0.5, 0.6, n + 0.25 * ( pf - 0.5 ) );
    float y = p.y - lowAt.y, lo = lowCloud.y * 3.0, hi = lo + lowCloud.y * 3.0 * ( 0.4 + 0.8 * n ) * ( 0.7 + 0.6 * pf );
    float v = smoothstep( lo, lo + 8.0, y ) * ( 1.0 - smoothstep( hi - 15.0, hi, y ) );
    return cover * v * ( 0.4 + 1.2 * smoothstep( 0.3, 0.75, pf ) );
  }
  // how much of what lies behind a stretch of the way from o along unit dir d, from a to b metres, the clouds hide.
  // Six steps on level planes fixed over the ground through the layer (as the patchy fog's planes are fixed in the
  // world: steps that went with the camera found a cloud in one frame and the air beside it in the next), each the
  // stretch of the way between its plane and the next; a plane past the surface fades over its own step.
  float lcCover( vec3 o, vec3 d, float a, float b ) {
    float y0 = lowAt.y + max( lowCloud.y * 0.15, lowCloud.y - 27.0 ), y1 = lowAt.y + lowCloud.y * 1.4 + lowCloud.z * 1.25;
    if ( abs( d.y ) < 0.002 ) return 0.0;
    float tau = 0.0;
    for ( int i = 0; i < 6; i ++ ) {
      // (closer together low down, where the clouds meet the trees: the planes at the share f^1.6 of the layer)
      float f = ( float( i ) + 0.5 ) / 6.0, fp = pow( f, 0.6 );
      float s = ( y0 + ( y1 - y0 ) * f * fp - o.y ) / d.y;
      if ( s <= a ) continue;
      float ds = min( ( y1 - y0 ) * 1.6 * fp / 6.0 / abs( d.y ), 160.0 );
      // (none right round the camera: driving into one, it thins away within some 40 m)
      float w = clamp( ( b - s ) / ds + 0.5, 0.0, 1.0 ) * smoothstep( 8.0, 40.0, s );
      if ( w > 0.0 ) tau += w * ds * lcDensity( o + d * s );
    }
    tau *= lowCloud.x;
    // (the higher layer, four planes from 3 to 6 times CLOUD HEIGHT)
    if ( lowAt.w > 0.0 ) {
      float h0 = lowAt.y + lowCloud.y * 3.0, h1 = lowAt.y + lowCloud.y * 6.2, hs = 0.0;
      for ( int i = 0; i < 4; i ++ ) {
        float s = ( h0 + ( h1 - h0 ) * ( float( i ) + 0.5 ) / 4.0 - o.y ) / d.y;
        if ( s <= a ) continue;
        float ds = min( ( h1 - h0 ) / 4.0 / abs( d.y ), 600.0 );
        float w = clamp( ( b - s ) / ds + 0.5, 0.0, 1.0 ) * smoothstep( 8.0, 40.0, s );
        if ( w > 0.0 ) hs += w * ds * lcHigh( o + d * s );
      }
      tau += hs * lowAt.w;
    }
    // about one part in twenty a metre through a dense cloud's middle
    return 1.0 - exp( - tau * 0.05 );
  }
`;
