// Engine sound synthesiser, run as an AudioWorklet (loaded verbatim from /engine-worklet.js, so it
// must stay self-contained). It is also imported by tools/engine-sound-test.mjs to render WAVs.
//
// The sound is built the way a real engine makes it: the crank turns through its 720 degree cycle, every
// cylinder fires at its own crank angle in firing order, and each firing sends a pressure pulse down its
// bank's exhaust. The pulses ring through the pipes (feedback combs) and the silencers (resonators), with
// intake roar, valvetrain / injector ticks, turbo hiss and overrun crackle on top. A loud pulse steepens
// as it runs down the pipe, so it arrives with a sharp front (edge), and the hard, buzzy harmonics that
// gives (the rasp that cuts through on a race track) are added by an exciter on the upper band. A turbo
// whistles: the compressor's tone (two slightly apart, so it shimmers rather than beeps, and an overtone),
// the rush of air through it, the scream of air through the blades, and a flutter from the exhaust pulses
// that drive the turbine. It is heard from the moment the turbine starts to spin (state.shaft) and sweeps
// up as it spools; on full boost the wastegate makes it waver, and after a lift it winds down. On the rev limiter
// the ignition is cut: the cylinders only pump air until it returns with a bark. Firing order, bank
// layout, pipe lengths and the silencer tune come from the car's config (src/engine-sounds.js).
// A diesel knocks (knock): its fuel lights by itself, all at once, and that jolt rings the engine block, a hard
// clatter from under the bonnet beside the soft note from the pipe.

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
// an upshift's swing as its gear goes in (below): how far the revs sit off the new gear's at each half swing,
// as a share of where they start, so that the swing dips 35 % below, comes back 12 % above, 5 % below, then
// dies away (Martin 2026-11-20; it was 47, 22 and 10)
const SWING = [1, 0.329, 0.113, 0.048], SWING_ON = 0.4;
function swingEnv(x) {
  const at = (i) => (i < SWING.length ? SWING[i] : SWING[SWING.length - 1] * SWING_ON ** (i - SWING.length + 1));
  const i = Math.floor(x), a = at(i);
  return a * (at(i + 1) / a) ** (x - i);
}

class Biquad {
  constructor() { this.b0 = 1; this.b1 = 0; this.b2 = 0; this.a1 = 0; this.a2 = 0; this.z1 = 0; this.z2 = 0; }
  set(type, f, Q, sr) {
    const w = 2 * Math.PI * clamp(f, 10, sr * 0.45) / sr, c = Math.cos(w), s = Math.sin(w), al = s / (2 * Q);
    let b0, b1, b2;
    if (type === 'lp') { b0 = (1 - c) / 2; b1 = 1 - c; b2 = b0; }
    else if (type === 'hp') { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = b0; }
    else { b0 = al; b1 = 0; b2 = -al; } // band-pass, 0 dB peak
    const a0 = 1 + al;
    this.b0 = b0 / a0; this.b1 = b1 / a0; this.b2 = b2 / a0; this.a1 = -2 * c / a0; this.a2 = (1 - al) / a0;
    return this;
  }
  run(x) {
    const y = this.b0 * x + this.z1;
    this.z1 = this.b1 * x - this.a1 * y + this.z2;
    this.z2 = this.b2 * x - this.a2 * y;
    return y;
  }
}

// An exhaust pipe as a damped feedback comb: the pulse runs to the open end and back.
class Pipe {
  constructor(sr, len, fb, damp) {
    this.N = 4096; this.buf = new Float32Array(this.N); this.i = 0; this.lp = 0;
    this.D = clamp(Math.round(2 * len / 343 * sr), 2, this.N - 1);
    this.fb = fb; this.damp = damp;
  }
  run(x) {
    const d = this.buf[(this.i - this.D + this.N) % this.N];
    this.lp += (d - this.lp) * this.damp;
    const y = x + this.fb * this.lp;
    this.buf[this.i] = y; this.i = (this.i + 1) % this.N;
    return y;
  }
}

// small deterministic RNG so every car always gets the same cylinder-to-cylinder character
function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

// A diesel measured off a recording (cfg.real): what is heard of the engine itself beside its pipe. Rows by revs say how
// loud each half order of the crank is (tone) and how loud the rattle is, a band at a time (noise); at idle the rattle
// comes in knocks, one a firing, each cylinder's its own and much alike from turn to turn, and as the revs rise the
// knocks run together into one even roar (knock), as they do on the recording.
const RT = 1024;
class Real {
  constructor(sr, c, n, seed) {
    const r = rng(seed); this.sr = sr; this.c = c; this.n = n; this.rows = c.rpm.length; this.B = c.bands.length; this.K = c.tone[0].length;
    this.f = c.bands.map((f) => new Biquad().set('bp', Math.min(f, sr * 0.42), c.q || 1.1, sr));
    this.ph = new Float32Array(this.K); for (let k = 0; k < this.K; k++) this.ph[k] = r() * 6.2832;
    this.tab = new Float32Array(this.rows * (RT + 1)); this.todo = 0;
    this.L = Math.round(sr * 0.05); this.rep = new Float32Array(this.L * n); for (let i = 0; i < this.rep.length; i++) this.rep[i] = r() * 2 - 1;
    // (at revs the rattle comes back with every firing instead of running on as steady noise, which is heard as a hiss: `bind` how much of it, by revs, `alike` how much the cylinders share)
    if (c.bind) { const al = c.alike ?? 0.5, p = Math.sqrt(al), q = Math.sqrt(1 - al); this.p = p; this.q = q; this.com = new Float32Array(this.L); for (let i = 0; i < this.L; i++) this.com[i] = r() * 2 - 1; if (!c.drift) for (let i = 0; i < this.rep.length; i++) this.rep[i] = this.rep[i] * q + this.com[i % this.L] * p; }
    // (`drift`: what comes back is never quite the same twice, or it is heard as a loop: how much of it is new after each cycle)
    this.dr = c.bind && c.drift || 0; this.e1 = Math.sqrt(1 - this.dr); this.n1 = Math.sqrt(this.dr); this.e2 = (1 - this.dr) ** (0.5 / n); this.n2 = Math.sqrt(1 - this.e2 * this.e2); this.was = 0; this.bd = 0;
    // (the idle's own, `same`, stays as it was drawn)
    this.own = this.dr ? this.rep.map((v, i) => v * this.q + this.com[i % this.L] * this.p) : this.rep; this.wi = new Float64Array(this.B);
    this.lo = c.cylLo || new Array(n).fill(1); this.hi = c.cylHi || new Array(n).fill(1);
    this.fTop = new Biquad().set('lp', c.top || 9000, 0.65, sr); this.fLow = new Biquad().set('hp', c.low || 150, 0.7, sr);
    this.body = (c.body || []).map(([f, q, db]) => ({ f: new Biquad().set('bp', f, q, sr), g: 10 ** (db / 20) - 1 }));
    this.g = new Float64Array(this.B); this.gt = new Float64Array(this.B); this.wr = new Float64Array(this.B); this.wf = new Float64Array(this.B);
    this.cyl = 0; this.age = 1e9; this.aL = 0; this.aH = 0; this.eL = 0; this.eH = 0; this.tg = 1; this.tw = 1; this.i0 = 0; this.i1 = 0; this.mix = 0; this.tl = 0; this.tlt = 0; this.d = 0; this.lv = 0; this.hold = 0; this.warp = 0; this.wt = 0; this.on = 0;
    this.vR = 0.15; this.vT = 0.12; this.vW = 1.5;
  }
  // (one row of the tone table: a turn of the cycle as this row's orders make it; one a block, so nothing is long)
  build() {
    const R = this.todo++, a = this.c.tone[R], o = R * (RT + 1), t = this.tab;
    for (let k = 0; k < this.K; k++) {
      if (a[k] < -90) continue;
      const g = 10 ** (a[k] / 20), w = 6.283185307 * (k + 1) / RT, cw = Math.cos(w), sw = Math.sin(w);
      let x = g * Math.cos(this.ph[k]), y = g * Math.sin(this.ph[k]);
      for (let i = 0; i <= RT; i++) { t[o + i] += x; const q = x * cw - y * sw; y = x * sw + y * cw; x = q; }
    }
  }
  fire(cyl, rnd) {
    const v = 1 + this.vR * (rnd() * 2 - 1);
    this.cyl = cyl; this.age = 0; this.aL = this.lo[cyl] * v; this.aH = this.hi[cyl] * v;
    this.tw = 1 + this.vT * (rnd() * 2 - 1); this.wt = (rnd() * 2 - 1) * this.vW / 720 * RT;
  }
  // (what the revs, the throttle and the boost make of the rows, once a block)
  block(rpm, load, boost, idle, on, cut, free, len) {
    if (this.todo < this.rows) this.build();
    const c = this.c, P = c.rpm, sr = this.sr; let i = 0; while (i < this.rows - 2 && P[i + 1] < rpm) i++;
    const m = Math.max(0, Math.min(1, (rpm - P[i]) / (P[i + 1] - P[i]))), mix = (a) => a[i] + (a[i + 1] - a[i]) * m;
    this.i0 = i * (RT + 1); this.i1 = this.i0 + RT + 1; this.mix = m;
    const up = Math.max(0, Math.min(1, (rpm - idle - 100) / 700)), lift = up * (1 - Math.min(1, load * (free ? 3 : 1.6))), past = Math.max(0, rpm / P[this.rows - 1] - 1);
    const k = free ? 0.5 : 1, L = (on * (1 + 0.6 * past) * (cut ? 0.5 : 1)) * 10 ** ((c.load || 0) * load * boost / 20);
    const by = (a, d) => (a === undefined ? d : a.length ? mix(a) : a); this.vR = by(c.rough, 0.15); this.vT = by(c.toneRough, 0.12); this.vW = by(c.wander, 1.5);
    this.on = on; this.d = Math.min(1, mix(c.knock) * (1 + (c.knockLoad ?? 0.8) * load * (1 - boost) * up) * (1 - 0.7 * lift));
    this.tlt = L * 10 ** (-(c.liftTone ?? 6) * k * lift / 20);
    const nl = L * 10 ** (-(c.liftNoise ?? 8) * k * lift / 20), a = c.noise[i], b = c.noise[i + 1], idl = Math.max(0, 1 - up * 1.4), bd = c.bind ? mix(c.bind) : 0; this.bd = bd;
    for (let j = 0; j < this.B; j++) {
      this.gt[j] = nl * 10 ** ((a[j] + (b[j] - a[j]) * m) / 20);
      const s0 = (c.same?.[j] || 0) * idl, s = Math.max(0, (j < 4 ? bd * (c.bindLow ?? 1) : bd) - s0); this.wi[j] = Math.sqrt(s0); this.wr[j] = Math.sqrt(s); this.wf[j] = Math.sqrt(1 - s0 - s);
    }
    this.hold = Math.round((c.hold ?? 0.006) * sr); this.ka = 1 - Math.exp(-1 / (sr * (c.att ?? 0.0008))); this.kd = 1 - Math.exp(-1 / (sr * (c.dec ?? 0.004)));
    let pg = c.pilotGap ?? 0;
    // (`short`: no knock lasts longer than this share of the way to the next, or they run together at revs)
    if (c.short) { const w = 120 / Math.max(300, rpm) / this.n * c.short; this.hold = Math.min(this.hold, Math.round(w * sr)); this.kd = Math.max(this.kd, 1 - Math.exp(-1 / (sr * w * 0.7))); pg = Math.min(pg, w * 0.8); }
    this.pg = Math.round(pg * sr); this.pk = c.pilot ?? 0;
    this.ks = 1 - Math.exp(-1 / (sr * 0.006));
  }
  run(th, rnd) {
    const age = this.age++, ks = this.ks;
    // the knock's own rise and fall (a light one first, pilot, where the engine has one)
    const push = age < this.pg ? (age < this.pg * 0.45 ? this.pk : 0) : age < this.pg + this.hold ? 1 : 0;
    let w = push * this.aL; this.eL += (w - this.eL) * (w > this.eL ? this.ka : this.kd);
    w = push * this.aH; this.eH += (w - this.eH) * (w > this.eH ? this.ka : this.kd);
    const d = this.d, fl = 1 - d, pk = this.c.peak ?? 2, xl = fl + d * pk * this.eL, xh = fl + d * pk * this.eH;
    const fr = rnd() * 2 - 1; let rp = fr, ro = fr;
    if (age < this.L) {
      const at = this.cyl * this.L + age; rp = this.rep[at]; ro = this.own[at];
      if (this.dr > 0) { const o = this.com[age]; if (this.bd > 0) { this.rep[at] = rp * this.e1 + fr * this.n1; this.com[age] = o * this.e2 + this.was * this.n2; } rp = rp * this.q + o * this.p; }
    }
    this.was = fr;
    const g = this.g, gt = this.gt, wr = this.wr, wf = this.wf, wi = this.wi, F = this.f, split = this.c.split ?? 4;
    let y = 0;
    for (let j = 0; j < g.length; j++) { g[j] += (gt[j] - g[j]) * ks; y += F[j].run((ro * wi[j] + rp * wr[j] + fr * wf[j]) * (j < split ? xl : xh)) * g[j]; }
    y = this.fTop.run(this.fLow.run(y));
    this.tl += (this.tlt - this.tl) * ks; this.tg += (this.tw - this.tg) * 0.004; this.warp += (this.wt - this.warp) * 0.002;
    let p = th / 720 * RT + this.warp; if (p < 0) p += RT; else if (p >= RT) p -= RT;
    const k = p | 0, f = p - k, t = this.tab, a = this.i0 + k, b = this.i1 + k, u = t[a] + (t[a + 1] - t[a]) * f, v = t[b] + (t[b + 1] - t[b]) * f;
    y += (u + (v - u) * this.mix) * this.tl * this.tg;
    // (the block and its covers colour all of it, whatever the revs)
    const E = this.body;
    for (let j = 0; j < E.length; j++) y += E[j].f.run(y) * E[j].g;
    return y;
  }
}

export class EngineCore {
  constructor(sr) {
    this.sr = sr;
    this.in = { gear: 0, rpm: 800, throttle: 0, boost: 0, shaft: -1, on: 0, redline: 6500, idle: 800, cut: 0, free: 0, shift: 0, blip: 0, crackle: 0, over: 0, bark: 0, yank: 0, yankId: 0, yankTight: 0, growl: 0, hook: 0 };
    this.rpm = 800; this.load = 0; this.ld = 0; this.ovS = 0; this.blip = 0; this.crk = 0; this.ovr = 0; this.hp0 = 0; this.brk = 0; this.grw = 0;
    this.rpmE = 800; this.hPh = 0; this.hHz = 11; this.hA = 1; this.hL = 0; this.yId = 0; this.yA = 0; this.yT = 9; this.yk = 0; this.boost = 0; this.shaft = 0; this.on = 0; this.theta = 0;
    this.wp0 = 0; this.wp1 = 0; this.wp2 = 0; this.wjit = 0; this.wgPh = 0; this.wgRate = 4.5; this.wspin = 0;
    this.pulses = []; this.clicks = 0; this.clickAmp = 0; this.noise = rng(12345);
    this.n = 0; this.cfg = null; this.cutN = 0; this.idleS = 800;
    // (limVary: the cut as heard, cutS, follows the page's a few milliseconds late by a random amount each time;
    // cutSt is this cut's character)
    this.cutS = 0; this.cutW = 0; this.cutAt = 0; this.cutSt = { amp: 0.35, soft: 0, pop: 1, bark: 0.5 };
    this.cutN0 = 0; this.cutN1 = 0; this.cutHold = 0; this.early = 0; this.rpmWas = 0; this.fireTo = 0;
    // (limFall: the revs as heard through a cut that is held on, sinking by themselves, and climbing back after it)
    this.ownOn = 0; this.own = 0; this.fallK = 1;
    // anti-lag (cfg.antilag): how long the throttle has been shut, the run of bangs going, the crack of the
    // last one and the rattle's tick; bangs counts the big ones (the processor tells the page: a flame each)
    this.liftT = 0; this.alsRun = 0; this.alsK = 0; this.crack = 0; this.rtl = 0; this.bangs = 0;
    // a diesel's knock (cfg.knock): how hard it knocks now, and the jolts on their way to the block, two a firing:
    // samples still to wait, strength, and what is left of the one sounding
    this.knk = 0; this.kWait = [0, 0, 0, 0, 0, 0, 0, 0]; this.kAmp = [0, 0, 0, 0, 0, 0, 0, 0]; this.kNext = 0; this.kDue = 0; this.kRest = 0; this.kE = 0; this.kS = 0;
  }

  setConfig(c) {
    const sr = this.sr, r = rng(c.seed || 7);
    this.cfg = c;
    // firing events: [crank angle, cylinder index, bank]
    // (fireAt gives uneven firing intervals; stagger shifts each cylinder's pulse by up to that many
    // degrees, as unequal manifold runners do)
    const step = 720 / c.order.length;
    // (cylGain: a fixed strength for each cylinder, 1..n, on top: a boxer's long and short manifold runners)
    this.bias = c.order.map((_, i) => (1 + (r() * 2 - 1) * c.bias) * (c.cylGain ? c.cylGain[i] : 1));
    // (climb: how much less alike its firings are once the revs are up, where the idle is to stay as it is: `bias` a cylinder's own strength,
    // `stagger` its pulse up to that many degrees late, `rough` and `jitter` from one firing to the next)
    const cr = c.climb ? rng((c.seed || 7) + 3000) : null;
    this.cBias = cr && c.order.map(() => (cr() * 2 - 1) * c.climb.bias); this.cLate = cr && c.order.map(() => cr() * c.climb.stagger);
    this.events = c.order.map((cyl, k) => {
      const a = (c.fireAt ? c.fireAt[k] : k * step) + (c.stagger ? (r() * 2 - 1) * c.stagger : 0);
      return { a: ((a % 720) + 720) % 720, cyl, bank: c.bankOf(cyl) };
    });
    this.banks = c.pipes.map((p) => new Pipe(sr, p.len, p.fb, p.damp ?? 0.5));
    this.res = c.res.map(([f, q, g]) => ({ f: new Biquad().set('bp', f, q, sr), g }));
    this.lp1 = new Biquad(); this.lp2 = new Biquad();
    this.hp = new Biquad().set('hp', c.hp || 28, 0.7, sr);
    this.intakeBp = new Biquad().set('bp', c.intakeF, c.intakeQ || 1.2, sr);
    // smoothTop, for the loud open engines: the roar is cut off above its band, the ticks are band-limited
    // and fade with revs, and the turbo hiss sits lower. Otherwise their noise is heard as a sharp hiss
    // rather than a roar; the quieter engines keep their full, brighter top end.
    this.smooth = !!c.smoothTop;
    this.intakeLp = new Biquad().set('lp', c.intakeF * 2, 0.6, sr);
    this.tickF = this.smooth ? new Biquad().set('bp', c.tickF || 3500, 1.1, sr) : new Biquad().set('hp', c.tickF || 3500, 0.8, sr);
    this.hissBp = this.smooth ? new Biquad().set('bp', 1900, 1.2, sr) : new Biquad().set('bp', 2600, 0.9, sr);
    // rasp: the upper band of the exhaust note driven into an uneven soft clip (a pressure wave steepens on
    // its high side only), which adds harmonics of the firing note, then band-limited so it buzzes and does
    // not hiss
    this.rasp = c.rasp || 0; this.edge = c.edge || 0;
    this.exHp1 = new Biquad().set('hp', c.raspF || 1100, 0.7, sr); this.exHp2 = new Biquad().set('hp', c.raspF || 1100, 0.7, sr);
    this.exLp = new Biquad().set('lp', c.raspTop || 7000, 0.6, sr); this.exDc = new Biquad().set('hp', 400, 0.7, sr);
    // turbo whistle: level (0 = none) and pitch scale (a small turbo spins faster and sings higher)
    this.wh = c.turbo ? c.whistle ?? 1 : 0; this.whF = c.whistleF ?? 1; this.whA = c.whistleAir ?? 1;
    this.airBp = new Biquad().set('bp', 1500, 1.6, sr); this.bladeBp = new Biquad().set('bp', 3000, 7, sr);
    // anti-lag: the crack of a bang (broadband, its lowest part cut so it snaps rather than thumps) and the
    // rattle between them, ticks rung through two narrow bands (the hot manifold and its heat shield)
    this.als = c.antilag || 0; this.alsRattle = c.alsRattle ?? 1;
    this.crackHp = new Biquad().set('hp', c.crackF || 900, 0.7, sr);
    this.rtlBp1 = new Biquad().set('bp', c.rattleF || 2500, 5, sr); this.rtlBp2 = new Biquad().set('bp', (c.rattleF || 2500) * 1.62, 7, sr);
    this.pulses.length = 0;
    // a diesel's knock: the block and its covers ring at a few notes of their own (knockRes, as res), and no two
    // cylinders knock alike (knockBias), which is what makes the clatter lope along at half the crank's speed
    this.real = c.real ? new Real(sr, c.real, c.order.length, c.real.seed || (c.seed || 7) + 2000) : null;
    this.knock = c.knock || 0;
    if (this.knock) {
      const k = rng((c.seed || 7) + 1000);
      this.kBias = c.order.map(() => 1 + (k() * 2 - 1) * (c.knockBias ?? 0.35));
      this.kRes = c.knockRes.map(([f, q, g]) => ({ f: new Biquad().set('bp', f, q, sr), g }));
      this.kAmp.fill(0); this.kDue = 0; this.kRest = 0; this.kE = 0; this.kS = 0;
    }
  }

  set(o) { Object.assign(this.in, o); }

  fire(ev) {
    const c = this.cfg, rpm = this.rpmE, n = this.noise, ld = this.ld, ov = this.ovr;
    const idle = this.idleS, overrun = ld < 0.05 && rpm > idle + 500;
    // (dragged past the redline the valves float: every firing comes out different; and a race engine's wild
    // cams make its idle lumpy, roughIdle: no two firings alike until the revs come up)
    // (ovRough, ovNoise, ovJitter: on the overrun, revs falling with the throttle shut, the firings come out unlike each other,
    // with more air in them and less on the beat; os is how far into the overrun, faded in and out)
    const os = this.ovS;
    const up = c.climb ? clamp((rpm - idle - 300) / 900, 0, 1) * (0.4 + 0.6 * ld) : 0;
    const rgh = c.rough * (1 + 5 * ov) + (c.roughIdle || 0) * (1 - ld) * clamp(1 - (rpm - idle) / 1500, 0, 1) + (c.ovRough || 0) * os + (up && c.climb.rough * up);
    let amp = (c.base + (1 - c.base) * ld) * (this.bias[ev.cyl - 1] + (up && this.cBias[ev.cyl - 1] * up)) * (1 + (n() * 2 - 1) * rgh);
    let nz = c.noise * (0.6 + 0.8 * ld) + (c.ovNoise || 0) * os, tauDeg = c.pulseDeg * (0.85 + 0.3 * ld);
    // an upshift biting: the first firings in the new gear bark, harder and sharper (src/audio-shift.js)
    const bk = this.brk;
    if (bk > 0.02) { amp *= 1 + 1.6 * bk; tauDeg *= 1 - 0.25 * bk; }
    // (and through the yank the combustion is loaded hard while the gear drags the revs down, eased as
    // they spring back: the firings swell and thin with the swing)
    if (this.yk) { amp *= 1 + 0.45 * this.yk; nz *= 1 + 0.5 * Math.abs(this.yk); }
    const cutNow = c.limVary ? this.cutS : this.in.cut, cs = this.cutSt;
    if (cutNow || this.in.shift) {
      // ignition cut on the rev limiter (or for an upshift): the cylinder only pumps air, and on a hot,
      // loud engine some of the unburnt charge goes off in the exhaust (a shift crackles more)
      this.cutN++;
      // (limVary: each limiter cut its own, so a long spell on the limiter does not buzz the same: how much is
      // cut, now and then a soft cut that lets every other firing through weakly, more or fewer pops)
      const own = c.limVary && cutNow && !this.in.shift;
      if (own && cs.soft && (this.cutN & 1)) amp *= cs.soft;
      else { amp *= own ? cs.amp : c.cutAmp ?? 0.35; nz *= 0.7; }
      if (c.pops && n() < c.pops * (this.in.shift ? 3 : 0.8) * (own ? cs.pop : 1)) { amp = 1.3 + n() * 1.2; nz = 0.7; tauDeg = c.pulseDeg * 0.6; }
      // (anti-lag keeps firing into the pipe through an upshift's cut: it bangs in the gap)
      if (this.als && this.in.shift && n() < this.als * 0.9) ({ amp, nz, tauDeg } = this.bang());
    } else if (this.cutN) {
      // the first firings after the cut light what collected meanwhile: the bark of an engine on its limiter
      amp *= 1 + (c.limVary ? cs.bark : c.limBark ?? 0.5) * Math.min(1, this.cutN / 3); this.cutN = Math.max(0, this.cutN - 3);
    }
    if (overrun) {
      amp *= c.overrun ?? 0.8;
      // fuel cut on the overrun: unburnt mixture now and then lights in the hot exhaust, much more just
      // after a downshift's blip (crackle) and when the engine is dragged past its redline (over)
      const pp = c.pops || 0, cr = this.crk;
      const pop = (pp * (1 + 5 * cr) + (c.crackle ?? 0.06) * cr + (pp ? 0.12 : 0.04) * ov) * clamp((rpm - 2500) / 3000, 0, 1);
      if (pop > 0 && n() < pop) { amp = 1.6 + n() * 1.4; nz = 0.7; tauDeg = c.pulseDeg * 0.6; }
    } else if (ov > 0.05 && n() < 0.08 * ov) amp *= 0.3;          // (a misfire)
    // anti-lag (a rally engine's misfiring system): from the moment of a lift the throttle is held cracked and
    // the ignition retarded far past the top, so the charge burns in the manifold to keep the turbine spinning.
    // Bangs, coming in runs (one hot bang lights the next), and now and then a firing between them spits
    const a = this.alsK;
    if (a > 0.01 && !this.in.shift) {
      if (n() < this.als * a * (1 + 1.6 * this.alsRun)) ({ amp, nz, tauDeg } = this.bang());
      else { this.alsRun *= 0.55; if (n() < 0.3 * a) { amp = 0.8 + n() * 0.6; nz = 0.6; tauDeg = c.pulseDeg * 0.5; } }
    }
    // (pulseMax: an open race exhaust's pulse stays short at low revs too, s; so its idle is hard and bright)
    const tau = clamp(tauDeg / (rpm * 6) * this.sr, this.sr * 0.00022, this.sr * (c.pulseMax || 0.004));
    // no two combustions are alike: the pulse also lands a fraction of a degree early or late
    const late = Math.max(0, (n() * 2 - 1) * c.jitter * (1 + 3 * ov + (c.ovJitter || 0) * os) / (rpm * 6) * this.sr) + (up && (this.cLate[ev.cyl - 1] + n() * c.climb.jitter) * up / (rpm * 6) * this.sr);
    // (edge: the pulse rises in a fraction of its blowdown time, the front of a near-shock wave; louder and
    // more so under load)
    const rise = tau * (1 - this.edge * (0.55 + 0.3 * ld));
    if (this.pulses.length < 24) this.pulses.push({ bank: ev.bank, amp, nz, tau, rise, t: -late });
    if (this.knk > 0.001) this.knockAt(ev, rpm);
    if (this.real) this.real.fire(ev.cyl - 1, n);
    // valvetrain / injector tick for this cylinder. With smoothTop it is heard at idle and low revs, then
    // lost under the engine (kept up on a loud engine, the ticks run together into a sharp hiss)
    const quiet = clamp(1 - (rpm - idle) / (0.3 * this.in.redline), 0, 1);
    this.clicks = Math.round(this.sr * 0.00035);
    this.clickAmp = c.tick * (this.smooth ? 0.12 + 0.88 * quiet : 0.4 + 0.6 * rpm / this.in.redline);
  }

  // one firing's knock: the small pilot injection lights first, a light tap, and the main one some 14 crank degrees
  // after it, the hard one
  knockAt(ev, rpm) {
    const n = this.noise, a = this.knk * this.kBias[ev.cyl - 1] * (0.75 + 0.5 * n()), gap = (13 + 3 * n()) / (rpm * 6) * this.sr;
    for (let j = 0; j < 2; j++) {
      const i = this.kNext; this.kNext = (i + 1) & 7;
      if (!(this.kAmp[i] > 0)) this.kDue++;
      this.kWait[i] = Math.round(j * gap); this.kAmp[i] = j ? a : a * (this.cfg.pilot ?? 0.4);
    }
    this.kRest = Math.round(this.sr * 0.1);
  }

  // (the jolts due now, each a push of a quarter of a millisecond, through the block's own notes; nothing to work out
  // from a tenth of a second after the last one, coasting with no fuel)
  knockRun(fall) {
    if (this.kRest <= 0) return 0;
    if (this.kDue > 0) {
      const w = this.kWait, a = this.kAmp;
      for (let i = 0; i < 8; i++) if (a[i] > 0 && --w[i] < 0) { this.kE += a[i]; a[i] = 0; this.kDue--; }
    }
    const R = this.kRes;
    if (--this.kRest === 0) { this.kE = this.kS = 0; for (let i = 0; i < R.length; i++) R[i].f.z1 = R[i].f.z2 = 0; return 0; }
    this.kE *= fall; this.kS += (this.kE - this.kS) * 0.35;
    const x = this.kS * (0.8 + 0.4 * this.noise());
    let y = 0;
    for (let i = 0; i < R.length; i++) y += R[i].f.run(x) * R[i].g;
    return y;
  }

  // one anti-lag bang: a hard, short pulse, its crack on top, and the run it starts
  bang() {
    const n = this.noise, k = n(), amp = 2.3 + 2.2 * k;
    this.alsRun = Math.min(1, this.alsRun + 0.5);
    // (the crack: a snap of noise over the pulse, louder for the bigger bangs; the biggest are seen, a flame)
    this.crack = Math.max(this.crack, 0.45 + 0.75 * k);
    if (k > 0.6) this.bangs++;
    return { amp, nz: 0.75, tauDeg: this.cfg.pulseDeg * (0.4 + 0.2 * n()) };
  }

  process(out) {
    const c = this.cfg; if (!c) { out.fill(0); return; }
    const sr = this.sr, I = this.in, n = this.noise, len = out.length;
    // per-block smoothing and filter updates
    const kr = 1 - Math.exp(-len / (sr * 0.025)), kl = 1 - Math.exp(-len / (sr * 0.06));
    // a touch of idle lope: real engines never hold their idle exactly
    const lope = I.rpm < I.idle + 150 ? Math.sin(this.n / sr * 2.3) * c.lope + Math.sin(this.n / sr * 0.7) * c.lope * 0.6 + (c.lopeFast ? Math.sin(this.n / sr * 9.1) * c.lopeFast : 0) : 0;
    this.idleS = I.idle;
    // limVary (s): the page steps the cut at its frame rate, so a long spell on the limiter bounces on a grid of
    // whole frames; heard, each cut starts and ends up to limVary later, and each gets a character of its own.
    // limGap (s): the cut as heard holds on a while and then fires a while, together about limGap at the least,
    // so a quick refire on spinning wheels (loose ground in 1st: the page bounced every 50 ms) is not heard as
    // a buzz; limLong: that share of the cuts hold one and a half to two and a half times limGap, a long lazy bounce; limEarly (rpm): now and
    // then the cut is heard a little before the redline. Only the sound: the car's own limiter, which sets its
    // pace on loose ground, is left as it is (Martin 2026-11-27)
    if (c.limVary) {
      const want = I.cut ? 1 : 0, sec = sr;
      if (want !== this.cutW) { this.cutW = want; this.cutAt = this.n + Math.floor(n() * c.limVary * sec); }
      let go = this.cutS !== this.cutW && this.n >= this.cutAt;
      // (the hold, the long bounces and the early cuts only in the low gears, limGears (default 2), where the
      // wheels spin on the limiter: in top gear at top speed the cut is heard as the car does it, Martin 2026-11-28)
      // (nor while the clutch is in and the engine revs freely, waiting at a start (Majoraadi's line, the race grid):
      // there it bounces off the limiter as quickly as the car does, Martin 2026-11-30: "bouncing quicker again, but
      // do not change when already driving in gear")
      const low = !(I.gear > (c.limGears ?? 2)) && !I.free;
      // (the hold: a cut heard is not let go before its time is up, and once let go the engine is heard firing a
      // while before the next, whatever the page does meanwhile)
      if (go && this.cutS && low && this.n - this.cutN0 < this.cutHold) go = false;
      if (go && !this.cutS && low && this.n < this.fireTo) go = false;
      // (limFall: nor before the revs heard have climbed back up to the engine's after a bounce that sank low)
      const back = !this.ownOn || I.rpm - this.own <= 150;
      if (go && !this.cutS && low && !back) go = false;
      // (heard early: revs near the redline, rising, on the throttle, and not straight after a cut)
      if (!go && !this.cutS && low && c.limEarly && I.throttle > 0.5 && I.rpm >= I.redline - this.early && I.rpm > this.rpmWas && this.n >= this.fireTo && back) go = true;
      if (go) {
        this.cutS = this.cutS ? 0 : 1;
        if (this.cutS) {
          const st = this.cutSt, k = c.cutAmp ?? 0.35;
          st.amp = k * (0.35 + 1.1 * n()); st.soft = n() < 0.3 ? 0.45 + 0.35 * n() : 0;
          st.pop = 0.4 + 1.8 * n() * n(); st.bark = (c.limBark ?? 0.5) * (0.4 + 1.3 * n());
          this.cutN0 = this.n;
          // (limLongX: how long a long one holds, from and to, x limGap; default 1.5 to 2.5)
          const lx = c.limLongX || [1.5, 2.5];
          this.cutHold = (c.limGap || 0) * sec * (n() < (c.limLong || 0) ? lx[0] + (lx[1] - lx[0]) * n() : 0.35 + 0.25 * n());
          this.early = c.limEarly ? c.limEarly * n() * n() : 0;
          if (c.limFall && low) { this.own = this.ownOn ? Math.min(I.rpm, this.own) : I.rpm; this.ownOn = 1; this.fallK = 0.7 + 0.6 * n(); }
        } else { this.cutN1 = this.n; this.fireTo = this.n + (c.limGap || 0) * sec * (0.4 + 0.35 * n()); }
      }
      this.rpmWas = I.rpm;
      // limFall (rpm a second): a cut held on in the sound (limGap, limLong) goes on after the car's own has let go, and
      // with the ignition off that long the revs sink: while a cut is heard they fall at about this rate from where
      // it began (each cut its own, 0.7 to 1.3 of it), never above the car's own revs, at most limSag (rpm, default
      // 1600) under the redline; when it fires again they climb back at limRise (rpm a second, default twice limFall)
      // and the next cut waits for them. So a long bounce is also a low one, and no two reach as far down (Martin
      // 2026-12-05 of the LFA: "make the limiter bounces some a bit more longer or lower to the range or birng more
      // variety to the olength etc of the bounces"). Only the sound, and only in the low gears as the hold.
      if (c.limFall) {
        const dtb = len / sr;
        if (!low) this.ownOn = 0;
        else if (this.cutS) { if (this.ownOn) this.own = Math.max(I.redline - (c.limSag ?? 1600), this.own - c.limFall * this.fallK * dtb); }
        else if (this.ownOn) {
          this.own += (c.limRise ?? 2 * c.limFall) * dtb;
          if (this.own >= I.rpm) this.ownOn = 0;
        }
      }
    }
    // an upshift's gear going in with the revs still above its speed (src/audio-shift.js): the revs are
    // wrenched down at once, past the new gear's, and swing back about 8 times a second, dying out in a
    // couple of swings as the driveline winds up and springs back
    if (I.yankId !== this.yId) {
      this.yId = I.yankId; this.yA = I.yank || 0; this.yT = 0; this.yTi = I.yankTight || 0;
      if (this.yA > 0) this.rpm = Math.max(300, I.rpm);
    }
    this.rpm += (Math.max(300, (this.ownOn ? Math.min(I.rpm, this.own) : I.rpm) + lope) - this.rpm) * kr;
    let yOff = 0; this.yk = 0;
    if (this.yA > 0 && this.yT < 0.45) {
      // (per car: yank, the size of the swing, and yankHz, how fast it swings; it dies away over the same
      // half swings (SWING), so a slower one dies slower. yankTight (1st to 2nd): the gear snaps in, the
      // swing 60 % faster and so over sooner, and per car yankFirst times the size)
      const c = this.cfg, ti = this.yTi || 0, hz0 = c.yankHz ?? 8.2, hz = hz0 * (1 + 0.6 * ti);
      const a = this.yA * (c.yank ?? 0.55) * (ti ? c.yankFirst ?? 1 : 1);
      const env = swingEnv(2 * hz * this.yT), sw = Math.cos(6.2832 * hz * this.yT);
      yOff = a * env * sw;
      this.yk = Math.min(1, a / I.redline * 5) * env * sw;
      this.yT += len / sr;
    }
    // The tyres finding grip under power (src/audio-shift.js hook, rpm): the revs shudder about 11 times a second, each
    // swing a little quicker or slower and bigger or smaller than the last, as the tyres grab, the driveline winds up and
    // they let go again (a Focus RS WRC 04 at Goodwood, Martin 2026-11-30: 10.7-12.6 Hz, 270-700 rpm from top to bottom,
    // and the engine no louder or quieter through it, so no cut). On the limiter only downwards.
    let hOff = 0;
    this.hL += ((I.hook || 0) - this.hL) * (1 - Math.exp(-len / (sr * 0.03)));
    if (this.hL > 1) {
      this.hPh += this.hHz * len / sr;
      if (this.hPh >= 1) { this.hPh -= 1; this.hHz = 11.3 * (0.88 + 0.24 * n()); this.hA = 0.6 + 0.7 * n(); }
      const w = Math.sin(6.2832 * this.hPh) * this.hL * this.hA;
      hOff = this.rpm + this.hL > I.redline ? -0.5 * (this.hL * this.hA + w) : w;
    }
    this.rpmE = Math.max(300, this.rpm + yOff + hOff);
    this.load += (I.throttle - this.load) * kl;
    // a downshift's blip opens the throttle faster than the pedal smoothing would let it (src/audio-shift.js)
    this.blip += ((I.blip || 0) - this.blip) * (1 - Math.exp(-len / (sr * 0.012)));
    this.crk += ((I.crackle || 0) - this.crk) * kr;
    this.ovr += ((I.over || 0) - this.ovr) * (1 - Math.exp(-len / (sr * 0.04)));
    this.brk += ((I.bark || 0) - this.brk) * (1 - Math.exp(-len / (sr * 0.01)));
    // growl: the chase camera dropped back at speed hears a grittier engine (src/audio.js, Martin 2026-11-20)
    this.grw += ((I.growl || 0) - this.grw) * (1 - Math.exp(-len / (sr * 0.3)));
    this.ld = Math.max(this.load, this.blip);
    // (the overrun as the firings hear it, ovRough etc.: throttle shut and the revs well over idle, in over about 80 ms)
    if (c.ovRough || c.ovNoise || c.ovJitter) this.ovS += ((this.ld < 0.05 && this.rpmE > I.idle + 500 ? 1 : 0) - this.ovS) * (1 - Math.exp(-len / (sr * 0.08)));
    this.boost += (I.boost - this.boost) * kl;
    this.shaft += ((I.shaft >= 0 ? I.shaft : I.boost) - this.shaft) * kl;
    this.on += ((I.on ? 1 : 0) - this.on) * (1 - Math.exp(-len / (sr * 0.05)));
    // anti-lag is armed on a lift from 3000 rpm, fully from 4500 (it would only stall the idle); after a few
    // seconds of coasting it eases off (a works car's system has a timer, to save the turbine and the pipe)
    if (this.als) {
      this.liftT = I.throttle <= 0.02 && I.on ? this.liftT + len / sr : 0;
      const lo = this.cfg.alsRpm || 3000, want = this.liftT > 0 ? clamp((this.rpmE - lo) / 1500, 0, 1) * (this.liftT < 3 ? 1 : Math.max(0.35, 1 - (this.liftT - 3) / 3)) : 0;
      this.alsK += (want - this.alsK) * (1 - Math.exp(-len / (sr * (want > this.alsK ? 0.03 : 0.08))));
    }
    const rpm = this.rpmE, load = this.ld, rr = rpm / I.redline, ov = this.ovr, bl = this.blip;
    if (this.knock) {
      // how hard a diesel knocks: most at idle and floored before the boost has come (cold, thin air: the fuel waits,
      // then goes off at once), less at full boost and high revs, where it lights as it goes in; and not at all with
      // the throttle shut over idle, where it gets no fuel
      const fuel = Math.max(clamp(load * 12, 0, 1), clamp(1 - (rpm - I.idle - 150) / 450, 0, 1)), cut = I.shift || I.cut ? 0.15 : 1;
      const want = fuel * cut * (1 - 0.15 * load * this.boost + 0.35 * load * (1 - this.boost)) * (1 - 0.35 * clamp(rr, 0, 1));
      this.knk += (want - this.knk) * (1 - Math.exp(-len / (sr * 0.03)));
    }
    const bright = c.lp0 + c.lpRpm * rpm / 1000 + c.lpLoad * load - (c.turbo ? c.turboMuffle * (1 - this.boost * 0.5) : 0);
    this.lp1.set('lp', bright, 0.6, sr); this.lp2.set('lp', bright * 1.6, 0.5, sr);
    // (idleUp: the whole engine that many times as loud at idle, less with every turn more and as it was from 800 rpm over it; by the revs alone,
    // or it would drop as one touches the throttle)
    const up = c.idleUp ? 1 + (c.idleUp - 1) * clamp(1 - (rpm - this.idleS - 100) / 700, 0, 1) : 1;
    const gain = c.gain * this.on * (c.idleVol + (1 - c.idleVol) * (0.45 * rr + 0.55 * load * (0.5 + 0.5 * rr))) * (1 + 0.45 * this.brk) * up;
    // (a downshift's blip drives the engine harder into its saturation: a heavier growl; so, a little, does
    // the camera dropping back)
    const drive = c.drive * (0.6 + 0.4 * load) * (1 + 0.5 * bl + 0.25 * this.grw), dn = Math.tanh(drive);
    const dTheta = rpm * 6 / sr;
    const ev = this.events, banks = this.banks, res = this.res, pulses = this.pulses;
    const intake = c.intake * load * (0.15 + rr) * (1 + 1.5 * bl), hiss = c.turbo ? c.hiss * this.boost * this.boost : 0;
    // (more growl in a downshift's blip, and more still in an upshift's bark; and with the camera back. raspIdle: the
    // share left at idle, more on an open race exhaust; on the overrun higher up it is the usual 0.3)
    const ri = 0.3 + ((c.raspIdle ?? 0.3) - 0.3) * clamp(1 - (rpm - this.idleS) / 1500, 0, 1), rasp = this.rasp * (ri + (1 - ri) * load) * (0.25 + 0.75 * clamp(rr, 0, 1)) * (1 + ov + bl + 1.2 * this.brk + 0.7 * this.grw), rk = c.raspDrive || 6;
    // over-rev: the straight-cut gears howl as the wheels drag the engine past its limit
    // (its pitch wanders a little with the shaft's wind-up, so it is not a pure test tone)
    if (ov > 0.001) this.hjit = (this.hjit || 0) * 0.85 + (n() * 2 - 1) * 0.004;
    const hl = 0.05 * ov * this.on * (c.howl ?? 1), hf = rpm / 60 * (c.howlTeeth ?? 19) * (1 + (this.hjit || 0)) / sr;
    // the turbine: heard as soon as it starts to spin, sweeping up as it spools (the build-up), on a lift
    // it runs on and spins down (shaft), the whine falling under the blow-off
    let wl = 0, wf = 0, wd = 0, wfd = 0, wsp = 0;
    if (this.wh > 0) {
      const lifted = I.throttle <= 0, b = this.boost, sh = this.shaft;
      const want = lifted ? Math.max(b, sh * 0.8) : Math.max(b, sh);
      // the heavy turbine wheel takes its time to come up to speed: the whistle sweeps up behind the boost
      this.wspin += (want - this.wspin) * (1 - Math.exp(-len / (sr * (want > this.wspin ? 0.45 : 0.12))));
      const spin = this.wspin;
      const lv = lifted ? 0.3 * sh * sh : 0.15 * spin + 0.3 * spin * spin * spin + 0.55 * b * b;
      // on full boost the wastegate holds the pressure, cracking open and shut: the whistle wavers
      this.wgRate += (3.5 + n() * 3 - this.wgRate) * 0.02;
      this.wgPh += len / sr * this.wgRate; if (this.wgPh > 1) this.wgPh -= 1;
      const gate = clamp((b - 0.85) / 0.15, 0, 1);
      wl = 0.055 * this.wh * this.on * lv * (1 + gate * 0.13 * Math.sin(6.2832 * this.wgPh));
      this.wjit = this.wjit * 0.9 + (n() * 2 - 1) * 0.0015;         // turbulence: the pitch is never quite steady
      wf = (850 + 2900 * Math.pow(spin, 1.5) + rpm * 0.08) * this.whF * (1 + this.wjit + gate * 0.004 * Math.sin(6.2832 * this.wgPh)) / sr;
      this.airBp.set('bp', wf * sr * 0.6, 1.6, sr);
      this.bladeBp.set('bp', Math.min(wf * sr * 1.51, sr * 0.4), 7, sr);
      wd = ev.length / 720;                                          // exhaust pulses per crank degree
      wfd = 0.08 + 0.3 * (1 - spin);                                 // the exhaust kicks a slow turbine hard
      wsp = spin;
    }

    // (the crack falls away in about two milliseconds, a rattle tick in under half of one; ticks come at random,
    // more of them the harder the anti-lag works. A bang is as loud as the engine flat out, not as the closed
    // throttle's quieter note: c.gain, not gain)
    const crackFall = Math.exp(-1 / (sr * 0.0022)), rtlFall = Math.exp(-1 / (sr * 0.00035));
    const rtlRate = this.als ? this.alsK * (60 + 160 * this.alsRun) * this.alsRattle / sr : 0;
    const crackLv = (c.crack ?? 0.9) * c.gain * this.on, rtlLv = 0.2 * c.gain * this.on * this.alsRattle;
    // (the knock comes from the engine, not the pipe: it grows with the throttle far less than the note does)
    const knLv = this.knock * c.gain * this.on * (0.35 + 0.65 * load), knFall = Math.exp(-1 / (sr * 0.00025));
    const real = this.real, realLv = c.gain * (c.realLv ?? 1) * up;
    if (real) real.block(rpm, load, this.boost, I.idle, this.on, I.cut || I.shift, I.free, len);
    for (let s = 0; s < len; s++) {
      const th0 = this.theta; let th1 = th0 + dTheta;
      for (let k = 0; k < ev.length; k++) {
        const a = ev[k].a;
        if ((th0 < a && th1 >= a) || (th1 >= 720 && a < th1 - 720)) this.fire(ev[k]);
      }
      if (th1 >= 720) th1 -= 720;
      this.theta = th1;

      // combustion pulses into their banks
      let b0 = 0, b1 = 0, env = 0;
      for (let p = pulses.length - 1; p >= 0; p--) {
        const P = pulses[p];
        if (P.t < 0) { P.t++; continue; }
        const x = P.t < P.rise ? P.t / P.rise : 1 + (P.t - P.rise) / P.tau;
        const e = x * Math.exp(1 - x);
        const v = P.amp * e * (1 - P.nz + P.nz * (n() * 2 - 1) * 1.7);
        if (P.bank === 0) b0 += v; else b1 += v;
        env += e * P.amp;
        if (++P.t > P.rise + P.tau * 8) pulses.splice(p, 1);
      }
      let y = banks.length > 1 ? banks[0].run(b0) + banks[1].run(b1) : banks[0].run(b0 + b1);
      // silencers / body resonances
      let r = y * c.dry;
      for (let k = 0; k < res.length; k++) r += res[k].f.run(y) * res[k].g;
      y = this.lp2.run(this.lp1.run(r));
      if (rasp > 0) {
        const u = this.exHp2.run(this.exHp1.run(y)) * rk;
        const w = u > 0 ? u / (1 + u) : u / (1 - 0.35 * u);        // uneven soft clip
        y += this.exDc.run(this.exLp.run(w)) * rasp;
      }
      // induction roar follows the intake pulses
      const roar = this.intakeBp.run(n() * 2 - 1);
      y += (this.smooth ? this.intakeLp.run(roar) : roar) * env * intake;
      // ticks
      if (this.clicks > 0) { this.clicks--; y += this.tickF.run((n() * 2 - 1) * this.clickAmp); }
      else { const ring = this.tickF.run(0); if (this.smooth) y += ring; }
      if (hiss > 0) y += this.hissBp.run(n() * 2 - 1) * hiss;
      y = this.hp.run(y);
      let o = Math.tanh(drive * y) / dn * gain;
      if (this.crack > 1e-3 || this.rtl > 1e-3 || rtlRate > 0) {
        // anti-lag's crack (after the saturation: a snap the engine's own drive would round off) and rattle
        const w = n() * 2 - 1;
        if (this.crack > 1e-3) { o += this.crackHp.run(w * this.crack) * crackLv; this.crack *= crackFall; }
        if (rtlRate > 0 && n() < rtlRate) this.rtl = 0.35 + 0.65 * n();
        const tk = this.rtl > 1e-3 ? w * this.rtl : 0;
        o += (this.rtlBp1.run(tk) + 0.7 * this.rtlBp2.run(tk)) * rtlLv; this.rtl *= rtlFall;
      }
      if (knLv > 0) o += this.knockRun(knFall) * knLv;
      if (real) o += real.run(this.theta, n) * realLv;
      if (hl > 1e-4) {
        this.hp0 += hf; if (this.hp0 > 1) this.hp0 -= 1;
        o += (Math.sin(6.2832 * this.hp0) + 0.35 * Math.sin(12.566 * this.hp0)) * hl * (0.75 + 0.25 * Math.sin(6.2832 * this.theta / 720 * ev.length));
      }
      if (wl > 1e-5) {
        this.wp0 += wf; this.wp1 += wf * 1.0071; this.wp2 += wf * 2;
        if (this.wp0 > 1) this.wp0 -= 1; if (this.wp1 > 1) this.wp1 -= 1; if (this.wp2 > 1) this.wp2 -= 1;
        const tone = Math.sin(6.2832 * this.wp0) + 0.55 * Math.sin(6.2832 * this.wp1) + 0.14 * Math.sin(6.2832 * this.wp2);
        const fp = this.theta * wd, am = 1 - wfd * 0.5 * (1 + Math.cos(6.2832 * (fp - Math.floor(fp))));
        o += (tone * 0.6 * am + this.airBp.run(n() * 2 - 1) * 2.2 * this.whA + this.bladeBp.run(n() * 2 - 1) * 2 * this.whA * wsp * am) * wl;
      }
      out[s] = o;
      this.n++;
    }
  }
}

if (typeof AudioWorkletProcessor === 'function') {
  class EngineProcessor extends AudioWorkletProcessor {
    constructor(opts) {
      super();
      this.core = new EngineCore(sampleRate);
      const po = opts && opts.processorOptions;
      if (po && po.config) this.core.setConfig(reviveConfig(po.config));
      if (po && po.state) this.core.set(po.state);
      this.tell = false; this.told = 0; this.wait = 0;
      this.port.onmessage = (e) => {
        const d = e.data;
        if (d.config) this.core.setConfig(reviveConfig(d.config));
        if (d.state) this.core.set(d.state);
        if (d.tell !== undefined) this.tell = !!d.tell;
      };
    }
    process(_in, outputs) {
      const o = outputs[0];
      this.core.process(o[0]);
      // (the player's own engine tells the page of its anti-lag bangs, for the flame at the pipe: at most
      // one message every 8 blocks, about 20 ms, with the count so far)
      if (this.tell && --this.wait <= 0 && this.core.bangs !== this.told) { this.told = this.core.bangs; this.wait = 8; this.port.postMessage({ bangs: this.told }); }
      for (let ch = 1; ch < o.length; ch++) o[ch].set(o[0]);
      return true;
    }
  }
  registerProcessor('engine-sound', EngineProcessor);
}

// configs travel through postMessage, so bank layout is sent as a plain array
export function reviveConfig(c) {
  const banks = c.banks;
  return { ...c, bankOf: (cyl) => banks[cyl - 1] };
}
