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
// hills with the car, z 1 where the surfaces draw them too (a computer's; a phone has the sky's alone).
export const LOW = { x: 0, y: 24, z: 40, w: 0.6 };
export const LOW_AT = { x: 0, y: 0, z: 0 };
// LOW_COL: the clouds' colour before the surfaces, the haze's own before the look's fdark darkens it (a cloud in
// front of a dark wood stands pale, as the haze far off does), set where the fog's colour is (fogPut in main.js)
export const LOW_COL = { x: 0.9, y: 0.6, z: 0.75 };

export const LOW_GLSL = /* glsl */ `
  uniform vec4 lowCloud;
  uniform vec3 lowAt;
  uniform vec3 lowCol;
  float lcHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
  float lcNoise( vec2 p ) {
    vec2 i = floor( p ), f = fract( p );
    f = f * f * ( 3.0 - 2.0 * f );
    return mix( mix( lcHash( i ), lcHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( lcHash( i + vec2( 0.0, 1.0 ) ), lcHash( i + vec2( 1.0, 1.0 ) ), f.x ), f.y );
  }
  // how dense the cloud is at a place (xz in the world, y over the eased ground): a cover of three sizes of noise
  // (about 170, 65 and 25 m), a floor that wanders from a seventh of CLOUD HEIGHT (into the treetops, a third of
  // the land) to 1.4 times it, a top that follows the cover, soft at both, and in some broad patches a cloud that is mostly air
  float lcDensity( vec3 p ) {
    float t = lowAt.x;
    vec2 q = p.xz * 0.006 + t * vec2( 0.011, 0.004 );
    q += 0.35 * vec2( sin( q.y * 1.7 + t * 0.02 ), cos( q.x * 1.3 - t * 0.017 ) );
    float n = 0.58 * lcNoise( q ) + 0.29 * lcNoise( q * 2.6 + vec2( 3.1, 7.7 ) - t * vec2( 0.006, 0.0 ) ) + 0.13 * lcNoise( q * 6.9 + vec2( 1.7, 4.4 ) );
    float cover = smoothstep( 0.5, 0.64, n );
    if ( cover <= 0.0 ) return 0.0;
    float w = lcNoise( q * 0.55 + vec2( 9.2, 2.6 ) );
    float lo = lowCloud.y * mix( 0.15, 1.4, smoothstep( 0.22, 0.78, w ) ), hi = lo + lowCloud.z * ( 0.35 + 0.9 * n );
    float y = p.y - lowAt.y;
    float v = smoothstep( lo, lo + 7.0, y ) * ( 1.0 - smoothstep( hi - 10.0, hi, y ) );
    float clear = mix( 1.0, 0.25 + 0.75 * smoothstep( 0.25, 0.7, lcNoise( q * 1.6 + vec2( 4.4, 8.1 ) ) ), lowCloud.w );
    return cover * v * clear;
  }
  // how much of what lies behind a stretch of the way from o along unit dir d, from a to b metres, the clouds hide.
  // Six steps on level planes fixed over the ground through the layer (as the patchy fog's planes are fixed in the
  // world: steps that went with the camera found a cloud in one frame and the air beside it in the next), each the
  // stretch of the way between its plane and the next; a plane past the surface fades over its own step.
  float lcCover( vec3 o, vec3 d, float a, float b ) {
    float y0 = lowAt.y + lowCloud.y * 0.15, y1 = lowAt.y + lowCloud.y * 1.4 + lowCloud.z * 1.25;
    if ( abs( d.y ) < 0.002 ) return 0.0;
    float tau = 0.0;
    for ( int i = 0; i < 6; i ++ ) {
      // (closer together low down, where the clouds meet the trees: the planes at the share f^1.6 of the layer)
      float f = ( float( i ) + 0.5 ) / 6.0, fp = pow( f, 0.6 );
      float s = ( y0 + ( y1 - y0 ) * f * fp - o.y ) / d.y;
      if ( s <= a ) continue;
      float ds = min( ( y1 - y0 ) * 1.6 * fp / 6.0 / abs( d.y ), 400.0 );
      // (none right round the camera: driving into one, it thins away within some 40 m)
      float w = clamp( ( b - s ) / ds + 0.5, 0.0, 1.0 ) * smoothstep( 8.0, 40.0, s );
      if ( w > 0.0 ) tau += w * ds * lcDensity( o + d * s );
    }
    // about one part in thirty a metre through a dense cloud's middle
    return 1.0 - exp( - tau * 0.033 * lowCloud.x );
  }
`;
