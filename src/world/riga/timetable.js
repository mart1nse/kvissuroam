// Where Riga's trams and trains are at any second. A line is a list of nodes some metres apart with a speed at each and the seconds it waits at its stops
// (public/data/riga/lines.json, made by tools/riga/lines.py, which also saw to it that no two of them are ever on one place). Every line sends a tram on its way
// each `every` seconds, so where all of them are follows from the clock the players share and from nothing else: two players look at the same tram.
// Nothing of three.js here: tools/riga/lines-test.mjs reads this file too.
// A line that ends where another one begins (Tallinn's main station: a train comes in, stands, and goes out the other way as a train of another line,
// tools/tln/trainlines.py) says how long it stands at its last node, and that other one its `first`, the node its front begins at: the length of a train on.

export class Line {
  constructor(d) {
    const n = d.v.length, m = d.closed ? n + 1 : n;
    this.ref = d.ref; this.tram = !!d.tram; this.closed = !!d.closed; this.every = d.every; this.ds = d.ds; this.n = n; this.first = d.first || 0;
    // the nodes (a closed round has its first once more at the end), its speed there and the second it comes to each
    this.x = new Float32Array(m); this.y = new Float32Array(m); this.z = new Float32Array(m); this.v = new Float32Array(m); this.t = new Float32Array(m); this.wait = new Float32Array(m);
    let x = 0, z = 0, dx = 0, dz = 0, y = 0;
    for (let i = 0; i < n; i++) {
      dx += d.p[2 * i]; dz += d.p[2 * i + 1]; x += dx; z += dz; y += d.y[i];
      this.x[i] = x / 100; this.z[i] = z / 100; this.y[i] = y / 100; this.v[i] = d.v[i] / 10;
    }
    for (let i = 0; i < d.stops.length; i += 2) this.wait[d.stops[i]] = d.stops[i + 1];
    if (m > n) { this.x[n] = this.x[0]; this.y[n] = this.y[0]; this.z[n] = this.z[0]; this.v[n] = this.v[0]; }
    let t = 0;
    for (let i = this.first + 1; i < m; i++) { t += this.wait[i - 1] + 2 * d.ds / (this.v[i - 1] + this.v[i]); this.t[i] = t; }
    if (!d.closed) t += this.wait[n - 1];
    // how long one is on its way, and how many there are at once
    this.long = t;
    this.count = d.closed ? Math.round(t / d.every) : Math.ceil(t / d.every);
    this.round = this.count * d.every;
    this.at = d.at;
    this.metres = (m - 1) * d.ds;
  }

  // How many metres along its line the front of tram k is at second `now` of the shared clock; -1 where it is not on the map just then.
  along(k, now) {
    let s = (now - this.at + k * this.every) % this.round;
    if (s < 0) s += this.round;
    const t = this.t;
    let a = 0, b = t.length - 1;
    if (s >= t[b]) return this.closed || s <= this.long ? this.metres : -1;
    while (b - a > 1) { const c = (a + b) >> 1; if (t[c] <= s) a = c; else b = c; }
    const u = s - t[a] - this.wait[a];
    if (u <= 0) return a * this.ds;
    // (from one node to the next it speeds up or slows down evenly)
    const v = this.v[a], w = this.v[b], T = 2 * this.ds / (v + w);
    return a * this.ds + (u >= T ? this.ds : v * u + (w - v) / (2 * T) * u * u);
  }

  // The place s metres along: into out[o] x, y, z. A smooth curve through the nodes, so a long car does not turn in steps.
  place(s, out, o) {
    const m = this.metres;
    if (this.closed) { s %= m; if (s < 0) s += m; }
    const f = Math.min(Math.max(s / this.ds, 0), this.x.length - 1.0001), i = f | 0, u = f - i, top = this.x.length - 1;
    const h = i > 0 ? i - 1 : this.closed ? top - 1 : 0, k = i + 2 <= top ? i + 2 : this.closed ? 1 : top;
    const a = -0.5 * u + u * u - 0.5 * u * u * u, b = 1 - 2.5 * u * u + 1.5 * u * u * u, c = 0.5 * u + 2 * u * u - 1.5 * u * u * u, d = -0.5 * u * u + 0.5 * u * u * u;
    out[o] = a * this.x[h] + b * this.x[i] + c * this.x[i + 1] + d * this.x[k];
    out[o + 1] = this.y[i] + (this.y[i + 1] - this.y[i]) * u;
    out[o + 2] = a * this.z[h] + b * this.z[i] + c * this.z[i + 1] + d * this.z[k];
  }
}
