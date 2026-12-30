// Real-world data for the cars. Performance comes out of the physics
// (torque curve, gearing, mass, drag); the "ref" block holds the factory
// figures the simulation is calibrated against (see tools/perf-test.mjs).

export const CARS = {
  w201: {
    id: 'w201',
    name: 'Mercedes-Benz 190E 2.6',
    short: '190E 2.6',
    tag: '190E',                // the online lists (Martin, 2026-11-23)
    year: 1987,
    blurb: 'W201 · 2.6 R6 · 118 kW · 4-speed automatic · rear-wheel drive',
    mass: 1305,                 // kerb 1230 kg (automatic) + driver
    wheelbase: 2.665,
    track: 1.428,               // 1437 front / 1418 rear (185/65 R15 on 6J x 15)
    cgFront: 0.47,              // share of wheelbase behind the front axle -> 53 % front weight
    cgHeight: 0.52,
    wheelRadius: 0.303,
    cdA: 0.33 * 1.93,
    drive: 'rwd',
    engine: {
      type: 'ice',
      idle: 750,
      redline: 6300,
      shiftRpm: 6000,
      // M103.940: 220 Nm @ 4600, 118 kW @ 5800
      torque: [[750, 150], [1500, 178], [2500, 198], [3500, 211], [4600, 220], [5200, 212], [5800, 194], [6300, 172], [6800, 130]],
      stallRpm: 2300,           // torque-converter stall speed
      converterGain: 1.75,
      brakeTorque: [28, 0.0045],   // off the throttle: 2.6 litres of six-cylinder friction and pumping, the gearbox's oil pump and one differential, about 55 Nm at 6000 rpm, through a converter that slips little on the overrun (0.19 g at the top of 1st, 0.09 g at 100 in 3rd), all of it on the rear wheels
    },
    gears: [4.25, 2.41, 1.49, 1.0],
    reverse: 5.67,
    finalDrive: 3.07,
    efficiency: 0.765,
    shiftTime: 0.5,
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 9.2, top: 210, powerKw: 118 },
  },
  crv: {
    id: 'crv',
    name: 'Honda CR-V 2.0 i-VTEC',
    short: 'CR-V 2.0',
    tag: 'CR-V',                // the online lists (Martin, 2026-11-23)
    year: 2007,
    blurb: 'RE5 · 2.0 R4 · 110 kW · 5-speed automatic · Real Time 4WD',
    mass: 1650,                 // kerb 1575 kg (automatic) + driver
    wheelbase: 2.62,
    track: 1.565,
    cgFront: 0.42,
    cgHeight: 0.66,
    wheelRadius: 0.362,
    cdA: 0.36 * 2.58,
    drive: 'awd',
    // Real Time 4WD: front drive, the rear clutch pack only bites once the fronts slip
    rearShare: 0, rearShareMax: 0.4,
    engine: {
      type: 'ice',
      idle: 750,
      redline: 6800,
      shiftRpm: 6500,
      // R20A2: 192 Nm @ 4200, 110 kW @ 6200
      torque: [[750, 130], [1500, 160], [2500, 176], [3500, 187], [4200, 192], [5000, 187], [6200, 169.4], [6800, 150], [7200, 110]],
      stallRpm: 2400,
      converterGain: 1.9,
    },
    gears: [2.785, 1.682, 1.129, 0.773, 0.566],
    reverse: 2.0,
    finalDrive: 4.5,
    efficiency: 0.8,
    shiftTime: 0.45,
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 12.2, top: 177, powerKw: 110 },
  },
  enyaq: {
    id: 'enyaq',
    name: 'Škoda Enyaq 80x',
    short: 'Enyaq 80x',
    tag: 'Enyaq',                // the online lists (Martin, 2026-11-23)
    year: 2023,
    blurb: 'MEB · two electric motors · 195 kW · single speed · all-wheel drive',
    note: 'Now with speed limiter removed',   // on its garage card (Martin 30 Nov 2026)
    mass: 2310,                 // kerb 2235 kg + driver
    wheelbase: 2.765,
    track: 1.577,               // 1587 front / 1567 rear
    cgFront: 0.51,
    cgHeight: 0.56,
    wheelRadius: 0.37,
    cdA: 0.257 * 2.63,
    drive: 'awd',
    // separate motors: rear PSM 150 kW / 310 Nm, front induction 80 kW / 162 Nm
    rearShare: 0.65,
    engine: {
      type: 'ev',
      maxPowerKw: 195,
      maxWheelForce: 11800,     // 425 Nm system torque through ~11:1 reduction
      maxRpm: 16000,            // the motors' top revs: about 200 km/h through the 11:1 gear, the car's top speed
      // lifting off slows it as in B (VW for this drivetrain: 0.13 g), up to the 100 kW Martin's own car shows
      regenG: 0.13, regenKw: 100,
    },
    gears: [11.0],
    reverse: 11.0,
    finalDrive: 1.0,
    efficiency: 0.9,
    shiftTime: 0,
    // no speed limiter (Martin 30 Nov 2026; the real car's is 160): the motors' revs set the top speed, about 198 km/h,
    // and up to 158 km/h it pulls exactly as before
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 6.9, top: 198, powerKw: 195 },   // top: the game's, without the limiter (the real car is held at 160)
  },
  rav4: {
    id: 'rav4',
    name: 'Toyota RAV4 2.0 4WD',
    short: 'RAV4 2.0',
    tag: 'RAV4',                // the online lists (Martin, 2026-11-23)
    year: 2020,
    blurb: 'XA50 · 2.0 R4 · 129 kW · Multidrive S automatic · all-wheel drive',
    mass: 1700,                 // kerb about 1625 kg + driver
    wheelbase: 2.69,
    track: 1.605,
    cgFront: 0.42,
    cgHeight: 0.66,
    wheelRadius: 0.364,
    cdA: 0.33 * 2.62,
    drive: 'awd',
    abs: 0.4,                   // a light anti-lock: the wheels half lock under a full stop, the car still steers a little
    // Dynamic Torque Control: front-biased, couples up to half to the rear
    rearShare: 0.25, rearShareMax: 0.5,
    engine: {
      type: 'ice',
      idle: 750,
      redline: 6900,
      shiftRpm: 6650,
      // M20A-FKS: 208 Nm @ 4300-5200, 129 kW @ 6600
      torque: [[750, 140], [1500, 170], [2500, 190], [3500, 202], [4300, 208], [5200, 208], [6000, 198], [6600, 186.6], [6900, 172], [7300, 120]],
      stallRpm: 2500,
      converterGain: 1.8,
    },
    // the CVT with its launch gear, driven as six stepped ratios
    gears: [3.38, 2.24, 1.62, 1.22, 0.93, 0.70],
    reverse: 3.1,
    finalDrive: 4.014,
    efficiency: 0.75,
    shiftTime: 0.3,
    limiter: null,
    ref: { zeroTo100: 10.7, top: 190, powerKw: 129 },
  },
  passat: {
    id: 'passat',
    name: 'Volkswagen Passat Variant 1.9 TDI',
    short: 'Passat TDI',
    tag: 'Passat',                // the online lists (Martin, 2026-11-23)
    year: 1998,
    blurb: 'B5 · 1.9 R4 TDI · 81 kW · 5-speed · front-wheel drive · tired DPF, smokes on throttle',
    mass: 1475,                 // kerb about 1395 kg + driver
    wheelbase: 2.703,
    track: 1.499,               // 1498 front / 1500 rear, 195/65 R15 on steel wheels with covers
    cgFront: 0.38,              // a cast-iron diesel hung out over the front axle: 62 % front weight
    cgHeight: 0.56,
    wheelRadius: 0.317,
    cdA: 0.285 * 2.12,
    drive: 'fwd',
    abs: 0.8,                   // Bosch ABS 5.3
    dpfSmoke: 1,                // black smoke on throttle (1 the most, a share of it on another diesel), and soot building up on the tailgate (see smoke.js)
    exhaust: { x: -0.42, y: 0.27, back: 0.99 },   // tailpipe: left, under the bumper, behind the rear axle
    engine: {
      type: 'ice',
      idle: 850,
      redline: 4800,
      shiftRpm: 4350,
      revDrop: 2400,            // heavy dual-mass flywheel: the revs sink slowly after a lift
      // AFN: 235 Nm @ 1900, 81 kW @ 4150 with the variable-vane turbo up to pressure
      torque: [[850, 105], [1300, 150], [1600, 200], [1900, 235], [2500, 232], [3000, 222], [3500, 206], [4150, 186.4], [4500, 160], [4800, 95], [5100, 40]],
      // ...and with no boost, a 1.9 litre diesel on its own
      turbo: {
        torqueOff: [[850, 95], [1500, 112], [2500, 122], [3500, 115], [4500, 95], [5100, 40]],
        onRpm: 1250,            // the VNT turbo starts building boost early...
        fullRpm: 1900,          // ...and is on full boost from here
        spool: 1.5,             // an old VNT turbo: a short wait before it comes in when you floor it
        dump: 6,
        bov: { kind: 'diesel', level: 0.9 },     // no throttle and no valve: the boost only breathes off
      },
      stallRpm: 2000,
      converterGain: 1.9,
    },
    gears: [3.778, 2.118, 1.36, 0.971, 0.756],
    reverse: 3.6,
    finalDrive: 3.389,
    efficiency: 0.86,
    shiftTime: 0.4,
    limiter: null,
    ref: { zeroTo100: 11.5, top: 193, powerKw: 81 },
  },
  mazda6: {
    id: 'mazda6',
    name: 'Mazda 6 Wagon 2.0',
    short: 'Mazda 6 2.0',
    tag: 'Mazda6',                // the online lists (Martin, 2026-11-23)
    year: 2019,
    blurb: 'GL · 2.0 R4 Skyactiv-G · 121 kW · 6-speed automatic · front-wheel drive',
    mass: 1575,                 // kerb about 1500 kg + driver
    wheelbase: 2.75,
    track: 1.59,
    cgFront: 0.40,
    cgHeight: 0.54,
    wheelRadius: 0.343,
    cdA: 0.28 * 2.30,
    drive: 'fwd',
    abs: 0.4,                   // a light anti-lock, as on the RAV4
    engine: {
      type: 'ice',
      idle: 700,
      redline: 6600,
      shiftRpm: 6300,
      // PE-VPS: 213 Nm @ 4000, 121 kW @ 6000
      torque: [[700, 145], [1500, 180], [2500, 200], [3500, 210], [4000, 213], [5000, 208], [6000, 192.6], [6600, 170], [7000, 120]],
      stallRpm: 2300,
      converterGain: 1.8,
    },
    gears: [3.552, 2.022, 1.452, 1.0, 0.708, 0.599],
    reverse: 3.893,
    finalDrive: 4.325,
    efficiency: 0.75,
    shiftTime: 0.35,
    limiter: null,
    ref: { zeroTo100: 10.5, top: 207, powerKw: 121 },
  },
  bz4x: {
    id: 'bz4x',
    name: 'Toyota bZ4X Touring AWD',
    short: 'bZ4X Touring',
    tag: 'bZ4X',                // the online lists (Martin, 2026-11-23)
    year: 2026,
    blurb: 'e-TNGA · two electric motors · 280 kW · single speed · all-wheel drive',
    note: 'Now with speed limiter removed',   // on its garage card (Martin 30 Nov 2026)
    mass: 2255,                 // kerb about 2180 kg + driver
    wheelbase: 2.85,
    track: 1.605,
    cgFront: 0.50,
    cgHeight: 0.52,              // battery pack in the floor
    wheelRadius: 0.37,
    cdA: 0.30 * 2.70,
    drive: 'awd',
    // two equal 268.6 Nm motors (Toyota UK tech specs, 2026)
    rearShare: 0.5,
    // its turning control (Toyota: more to the front turning in, more to the rear through the bend and more again out of
    // it, stability first on wheel slip; Martin 7 Dec 2026). Rear shares; Toyota gives no figures, these are estimates
    split: { turnIn: 0.4, mid: 0.7, exit: 0.75, slip: 0.5 },
    engine: {
      type: 'ev',
      maxPowerKw: 280,
      maxWheelForce: 17500,
      maxRpm: 16000,            // the motors' top revs: about 186 km/h through the 12:1 gear, the car's top speed
      // strongest of its four paddle levels: 100 kW at most (evkx.net); Toyota gives no g figure, an estimate
      regenG: 0.12, regenKw: 100,
    },
    gears: [12.0],
    reverse: 12.0,
    finalDrive: 1.0,
    efficiency: 0.93,
    shiftTime: 0,
    // no speed limiter (Martin 30 Nov 2026; the real car's is 180): the motors' revs set the top speed, about 183 km/h,
    // and up to 178 km/h it pulls exactly as before
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 4.5, top: 183, powerKw: 280 },   // top: the game's, without the limiter (the real car is held at 180)
  },
  f40: {
    tyreWidth: [0.245, 0.335],   // m, front and rear (for the tyre marks)
    id: 'f40',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Ferrari F40',
    short: 'F40',
    tag: 'F40',                // the online lists (Martin, 2026-11-23)
    year: 1987,
    blurb: 'F120A · 2.9 twin-turbo V8 · 352 kW (478 PS) · 5 speeds, driven as an automatic · rear-wheel drive',
    mass: 1330,                 // about 1255 kg with fluids (1100 kg dry) + driver
    wheelbase: 2.45,
    track: 1.60,                // 1594 front / 1606 rear
    cgFront: 0.58,              // mid-engined: 42 % front, 58 % rear
    cgHeight: 0.42,
    wheelRadius: 0.334,         // 335/35 ZR17 rear (245/40 ZR17 front)
    cdA: 0.34 * 1.83,
    drive: 'rwd',
    grip: 1.12,                 // Pirelli P Zero, 245 front / 335 rear: far more rubber than the saloons
    engine: {
      type: 'ice',
      idle: 1000,
      redline: 7750,
      shiftRpm: 7300,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 4,                // flat-plane V8: four firing pulses per revolution
      revDrop: 5500,            // light flywheel: revs fall fast when you lift
      revCut: 0.045, revCutDrop: 500,   // hard ignition cut at the limiter: the revs bounce a long way
      // F120A on full boost (1.1 bar, two IHI turbos): 577 Nm @ 4000, 352 kW @ 7000
      torque: [[1000, 300], [2000, 420], [3000, 530], [4000, 577], [5000, 568], [6000, 536], [7000, 480], [7750, 430], [8200, 300]],
      // ...and off boost: a 2.9 litre V8 at 7.8:1 compression, before the turbos wake up
      turbo: {
        torqueOff: [[1000, 170], [2500, 215], [4000, 245], [5500, 250], [7000, 225], [7750, 200], [8200, 150]],
        onRpm: 2400,            // boost starts building here...
        fullRpm: 4300,          // ...and can reach 1.1 bar from here
        spool: 1.6,             // spool-up rate (1/s) at the redline, slower at low revs: the famous lag
        dump: 9,                // the wastegate / blow-off dumps boost almost at once when you lift
        // blow-off valves open to the air: a loud pssh that often chatters out in chunks, and a short
        // one in the gap of an upshift on boost (src/audio-turbo.js)
        bov: { kind: 'vent', level: 1, chunks: 1, flutter: 0.15, shift: 1.6 },
      },
      stallRpm: 3600,
      rollStallRpm: 4200,       // floored on the move it bites like a dropped clutch: higher revs, and the rears go up in smoke once the boost arrives
      converterGain: 1.7,       // (only with ?launch=0: the cars start like manuals now)
      // floored in first the clutch is kept slipping at 4300 rpm, where the boost is full: its long first
      // gear and weak off-boost torque bogged in donuts and launches otherwise (src/cars/physics.js)
      clutchSlip: true,
    },
    // the 5-speed transaxle's ratios; the final figure includes the drop gears
    gears: [2.77, 1.71, 1.23, 0.96, 0.77],
    reverse: 2.46,
    finalDrive: 3.5,
    efficiency: 0.86,
    shiftTime: 0.3,
    limiter: null,
    abs: 0.2,                   // the real car has none; a touch so a full stop still steers a little (Martin 2026-11-22)
    ref: { zeroTo100: 4.1, top: 324, powerKw: 352 },
  },
  cgt: {
    tyreWidth: [0.265, 0.335],   // m, front and rear (for the tyre marks)
    id: 'cgt',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Porsche Carrera GT',
    short: 'Carrera GT',
    tag: 'Carrera GT',                // the online lists (Martin, 2026-11-23)
    year: 2004,
    blurb: 'Typ 980 · 5.7 V10 · 450 kW (612 PS) · 6 speeds, driven as an automatic · rear-wheel drive',
    mass: 1455,                 // kerb 1380 kg + driver
    wheelbase: 2.73,
    track: 1.587,               // 1612 front / 1587 rear
    cgFront: 0.58,              // mid-engined: about 42 % front, 58 % rear
    cgHeight: 0.43,
    wheelRadius: 0.354,         // 335/30 ZR20 rear (265/35 ZR19 front)
    cdA: 0.396 * 1.95,
    drive: 'rwd',
    grip: 1.14,                 // Michelin Pilot Sport, 265 front / 335 rear
    tc: 1,                      // traction control: holds the tyres at their grip limit while the wheel is straight
    tcSlip: 2,                  // ...but floored on the move it lets them spin up a little first
    engine: {
      type: 'ice',
      idle: 900,
      redline: 8400,
      shiftRpm: 8150,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 5,                // V10: five firing pulses per revolution
      revDrop: 4000,            // tiny ceramic clutch and flywheel, but kept spinning on a lift so it doesn't bog mid-donut
      revCut: 0.045, revCutDrop: 450,
      // 5.7 litre 68 degree V10: 590 Nm @ 5750, 450 kW @ 8000
      torque: [[900, 380], [2000, 465], [3000, 512], [4000, 550], [5000, 578], [5750, 590], [6500, 583], [7500, 557], [8000, 537], [8400, 505], [8800, 380]],
      stallRpm: 4200,           // (a launch slips the clutch high, so it pulls clear of the bog)
      rollStallRpm: 5600,       // floored on the move the clutch bites higher, like a manual
      converterGain: 1.6,
    },
    gears: [3.2, 1.87, 1.36, 1.07, 0.9, 0.75],
    reverse: 2.9,
    finalDrive: 4.44,
    efficiency: 0.88,
    shiftTime: 0.28,
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 3.9, top: 330, powerKw: 450 },
  },
  lfa: {
    tyreWidth: [0.265, 0.305],   // m, front and rear (for the tyre marks)
    id: 'lfa',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll, the physics as before
    name: 'Lexus LFA',
    short: 'LFA',
    tag: 'LFA',                 // the online lists
    year: 2012,
    blurb: '4.8 V10 · 412 kW · 9000 rpm · 6 speeds, driven as an automatic · rear-wheel drive',   // (two lines on the garage card at 1100 to 1920 px wide: no room for LFA10 and 560 PS beside the gearbox's words)
    mass: 1555,                 // kerb 1480 kg + driver (Lexus press data)
    wheelbase: 2.605,
    track: 1.57,                // 1580 front / 1570 rear
    cgFront: 0.52,              // front mid engine, rear transaxle: 48 % front, 52 % rear
    cgHeight: 0.45,             // (an estimate: dry sump, carbon tub)
    wheelRadius: 0.346,         // 305/30 ZR20 rear (265/35 ZR20 front), 20 inch forged BBS
    cdA: 0.745,                 // (Cd 0.31 on paper with the wing down; set so that it tops out at the real 325 km/h, drag and not the redline ending 6th)
    drive: 'rwd',
    grip: 1.18,                 // Bridgestone Potenza S001, 265 front / 305 rear, and launch control that works (an estimate: its 0-100 comes out 0.2 s behind the Carrera GT's here, as far behind over 400 m as the real cars)
    tc: 1,                      // traction control: holds the tyres at their grip limit while the wheel is straight
    tcSlip: 2,                  // ...but floored on the move it lets them spin up a little first
    engine: {
      type: 'ice',
      idle: 900,
      redline: 9000,
      shiftRpm: 8850,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 5,                // V10: five firing pulses per revolution
      revDrop: 6000,            // idle to the redline in 0.6 s on the real one (why its rev counter is a screen): forged everything, titanium rods and valves; it lets go of its revs nearly as quickly
      revCut: 0.04, revCutDrop: 400,
      // 1LR-GUE, 4.8 litre 72 degree V10: 480 Nm @ 6800 (nine tenths of it from 3700 to 9000), 412 kW @ 8700
      torque: [[900, 300], [2000, 378], [3000, 414], [3700, 434], [5000, 456], [6000, 472], [6800, 480], [8000, 468], [8700, 452], [9000, 440], [9500, 330]],
      stallRpm: 4200,           // (a launch slips the clutch high, so it pulls clear of the bog)
      rollStallRpm: 5600,       // floored on the move the clutch bites higher, like a manual
      converterGain: 1.6,
      brakeTorque: [36, 0.0046],   // off the throttle: 4.8 litres of ten-cylinder friction and pumping at 12 : 1, about 64 Nm at 6000 rpm (an estimate)
    },
    // six-speed gearbox in the rear transaxle; the engine turns it through a 1.259 counter gear at the front, so
    // the final drive here is 3.417 x 1.259 (press data: the gears top out at 83, 123, 167, 218 and 277 km/h, top
    // speed 325 in 6th). The real car's is an automated single-clutch box with paddles (ASG); here it is a manual
    // that the game shifts, as the Carrera GT's and the F40's (Martin 2026-12-05: "ake the two new cars gearboxes
    // manual, but just shifted automatically in the game"), so a change takes a manual's time.
    gears: [3.231, 2.188, 1.609, 1.233, 0.970, 0.795],
    reverse: 3.0,               // (not in the press data: an estimate)
    finalDrive: 4.302,
    efficiency: 0.88,
    shiftTime: 0.3,             // a manual change: clutch, lever, clutch (the real ASG: 0.2 s, 0.15 in its quickest mode)
    limiter: null,
    abs: 0.2,                   // a touch of anti-lock, as the other sports cars (Martin 2026-11-22)
    // its stability control (VDIM) under brakes at speed: the fronts are kept to what the rear tyres can balance from
    // 70 km/h on, wholly from 130, so a little steering and the brakes stamped on at speed no longer bring the tail
    // round (Martin 2026-12-05: "the hrear always wants to step out, even it seesm at the slightest of angles, causing
    // often a spin"); under 70 km/h braking into a turn rotates the car as on every other car (first from 90, wholly
    // from 150; Martin the same evening: "bring the brake in turn transition limit from 90kmh to 70kmh": the whole
    // rise moved down by 20, so that the speed at which a held key lets the tail go moves by as much)
    brakeKeep: [70, 130],
    ref: { zeroTo100: 3.7, top: 325, powerKw: 412 },
  },
  audi200: {
    id: 'audi200',
    name: 'Audi 200 Avant quattro 20V',
    short: '200 Avant',
    tag: '200 Avant',                // the online lists (Martin, 2026-11-23)
    year: 1990,
    blurb: 'Typ 44 · 2.2 R5 20V turbo · 162 kW (220 PS) · 5 speeds, driven as an automatic · quattro',
    mass: 1635,                 // kerb 1560 kg + driver
    wheelbase: 2.687,
    track: 1.511,               // 1514 front / 1511 rear
    cgFront: 0.41,              // the five-cylinder hangs ahead of the front axle: about 59 % front
    cgHeight: 0.55,
    wheelRadius: 0.326,         // 245/40 R18 on BBS wheels (was 215/60 ZR15)
    cdA: 0.34 * 2.06,
    drive: 'awd',
    rearShare: 0.5,             // Torsen centre differential, 50/50
    abs: 0.75,                  // Bosch ABS 2: keeps it steerable under a full stop, a little less sure than a modern system
    engine: {
      type: 'ice',
      idle: 800,
      redline: 6900,
      shiftRpm: 6550,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 2.5,              // five cylinders: two and a half firing pulses per revolution
      // 3B: 309 Nm from 1950 rpm, 162 kW @ 5700
      torque: [[800, 160], [1500, 255], [1950, 309], [3000, 309], [4500, 305], [5200, 291], [5700, 271], [6300, 238], [6900, 200], [7300, 140]],
      // ...and before the KKK K24 turbo is blowing
      turbo: {
        torqueOff: [[800, 130], [2000, 165], [4000, 180], [5500, 168], [6900, 140]],
        onRpm: 1400,
        fullRpm: 2300,
        spool: 3.2,
        dump: 9,
        whistle: 0.5,           // a small, well-silenced turbo
        bov: { kind: 'recirc', level: 0.8, flutter: 0.7 },   // a diverter valve: a whoosh, often after a stu-tu-tu of compressor surge
      },
      stallRpm: 2900,
      converterGain: 1.8,
      clutchSlip: 0.3,          // a bit of the slipping clutch (Martin 2026-11-23)
      brakeTorque: [32, 0.0042],   // off the throttle: 2.2 litres of five-cylinder friction and pumping (one more cylinder's rings and bearings than the 22B) plus three differentials, about 57 Nm at 6000 rpm (0.17 g at the top of 1st, 0.12 g at 100 in 2nd), split evenly by the Torsen
    },
    gears: [3.5, 1.889, 1.32, 0.967, 0.73],
    reverse: 3.455,
    finalDrive: 4.111,
    efficiency: 0.83,
    shiftTime: 0.4,
    limiter: null,
    ref: { zeroTo100: 6.7, top: 238, powerKw: 162 },
  },
  m3: {
    tyreWidth: [0.245, 0.265],   // m, front and rear (for the tyre marks)
    id: 'm3',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'BMW M3 Coupé',
    short: 'M3 E92',
    tag: 'M3',                // the online lists (Martin, 2026-11-23)
    year: 2008,
    blurb: 'E92 · 4.0 V8 · 309 kW (420 PS) · 7-speed M DCT · rear-wheel drive',
    mass: 1675,                 // 1580 kg DIN + M DCT + driver
    wheelbase: 2.761,
    track: 1.539,               // 1540 front / 1539 rear
    cgFront: 0.5,               // close to 50 : 50 with the driver aboard
    cgHeight: 0.52,
    wheelRadius: 0.335,         // 265/40 ZR18 rear (245/40 ZR18 front)
    cdA: 0.31 * 2.17,
    drive: 'rwd',
    grip: 1.1,
    tc: 1,                      // DSC and launch control
    tcSlip: 2,                  // M Dynamic mode: floored on the move the rears may spin up a little
    engine: {
      type: 'ice',
      idle: 800,
      redline: 8400,
      shiftRpm: 8250,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 4,
      revDrop: 4200,            // (falls off a lift slowly enough to pick straight back up)
      revCut: 0.04, revCutDrop: 350,
      // S65B40: 400 Nm @ 3900, 309 kW @ 8300
      torque: [[800, 270], [2000, 342], [3000, 382], [3900, 400], [5000, 398], [6500, 392], [7500, 378], [8300, 355.5], [8400, 350], [8800, 250]],
      stallRpm: 4200,           // launch control
      rollStallRpm: 5600,       // floored on the move the clutch bites higher, like a manual
      converterGain: 1.5,
    },
    gears: [4.78, 2.933, 2.153, 1.678, 1.39, 1.203, 1.0],
    reverse: 4.34,
    finalDrive: 3.154,
    efficiency: 0.89,
    shiftTime: 0.12,
    limiter: null,              // de-limited: the factory 250 km/h cap is off, drag and gearing set the top speed
    abs: 0.2,                   // a touch of anti-lock (Martin 2026-11-22)
    ref: { zeroTo100: 4.6, top: 300, powerKw: 309 },   // de-limited E92 M3: about 295-305 km/h true speed, set by drag in 7th
  },
  impreza: {
    tyreWidth: [0.235, 0.235],   // m, front and rear (for the tyre marks)
    id: 'impreza',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Subaru Impreza 22B STi',
    short: '22B STi',
    tag: 'STI',                // the online lists (Martin, 2026-11-23)
    year: 1998,
    blurb: 'GC8 · 2.2 flat-four turbo · 280 PS on paper, about 305 hp for real · 5 speeds, driven as an automatic · all-wheel drive',
    mass: 1345,                 // kerb 1270 kg + driver
    wheelbase: 2.52,
    track: 1.49,                // 1480 front / 1500 rear: the wide body of the rally car
    cgFront: 0.43,              // the flat four sits ahead of the front axle: about 57 % front with the driver in
    cgHeight: 0.48,             // ...but low: a boxer's crank is at hub height
    wheelRadius: 0.31,          // 235/40 ZR17 on 8.5J BBS wheels
    cdA: 0.36 * 2.05,
    drive: 'awd',
    rearShare: 0.65,            // DCCD centre differential left open: 35 : 65, the tail-happy setting (Martin's notes, 22 Nov)
    grip: 1.08,                 // Pirelli P Zero 235s under 1270 kg
    abs: 0.25,                  // the real car has none; a tad is left so a full stop still steers a little (Martin 2026-11-22)
    // one big tailpipe on the left; a downshift's crackle shows as a lick of flame there (smoke.js)
    exhaust: { x: -0.454, y: 0.255, back: 0.885, flame: true },
    engine: {
      type: 'ice',
      idle: 850,
      redline: 7900,
      shiftRpm: 7500,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 2,                // four cylinders: two firing pulses per revolution
      revDrop: 4200,
      brakeTorque: [30, 0.004],    // off the throttle: 2.2 litres of friction and pumping plus three differentials, about 54 Nm at 6000 rpm (0.19 g at the top of 1st, 0.12 g in 2nd, 0.05 g in 5th)
      revCut: 0.045, revCutDrop: 400,
      // EJ22G on full boost as stock cars measure, not as Subaru put it on paper (280 PS, 363 Nm, the
      // Japanese makers' agreed cap): about 385 Nm @ 3200 and 227 kW (305 hp) @ 6000 at the crank,
      // which is some 240 hp at the wheels (Martin's notes, 22 Nov)
      torque: [[850, 150], [1500, 205], [2000, 265], [2600, 342], [3200, 385], [4000, 385], [5000, 376], [6000, 361], [6500, 334], [7000, 300], [7900, 240], [8300, 150]],
      // ...and off boost: 2.2 litres at 8.0 : 1 compression
      turbo: {
        torqueOff: [[850, 125], [2000, 160], [3500, 182], [5000, 178], [6500, 160], [7900, 132], [8300, 100]],
        onRpm: 1900,            // nothing much below 2000...
        fullRpm: 3100,          // ...then it all arrives by 3200
        spool: 2.6,             // an IHI RHF5HB: a short wait when you floor it low down
        dump: 9,
        whistle: 0.8,
        bov: { kind: 'recirc', level: 0.85, flutter: 0.5 },   // the factory valve feeds the air back in: a whoosh, and a flutter when it is caught out
      },
      stallRpm: 3900,           // a launch slips the clutch high, all four wheels biting
      rollStallRpm: 5200,
      converterGain: 1.6,
      clutchSlip: 0.15,         // a touch of the slipping clutch (Martin 2026-11-23)
    },
    // close-ratio 5-speed (the STi Type R's set) on a 4.444 final drive, as the Japanese catalogue lists the
    // 22B: the gears top out at about 66, 99, 132 and 178 km/h, and 5th reaches the redline at 250
    gears: [3.083, 2.062, 1.545, 1.151, 0.825],
    reverse: 3.416,
    finalDrive: 4.444,
    efficiency: 0.78,              // three differentials to turn: 305 hp at the crank is about 240 at the wheels
    shiftTime: 0.3,
    limiter: null,              // no 180 km/h home-market cap: 5th runs out of revs at about 250
    ref: { zeroTo100: 4.7, top: 248, powerKw: 227 },   // the quickest road tests (they run 4.7 to 5.3 s); about 248 km/h unrestricted; power as measured, not the 206 kW on paper
  },
  focus: {
    // Ford Focus RS WRC 03 (Martin 2026-11-26): the white works car M-Sport built for the 2003 season, first out at
    // Rally New Zealand that April; Markko Märtin won the Acropolis (the last 20 km of Elatia-Zeli with the bonnet
    // flown up against the windscreen) and Finland in it. Sources cross-checked: Ford's press release
    // (ultimatecarpage, supercars.net), juwra.com, rallycars.com, crash.net, dirtfish. What none of them gives (gear
    // ratios, rev limit, the diffs' maps) is estimated and marked so. Body: a stand-in until Martin's scan arrives.
    tyreWidth: [0.225, 0.225],   // m, front and rear (for the tyre marks)
    id: 'focus',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Ford Focus RS WRC 03',
    short: 'Focus WRC',
    tag: 'Focus WRC',              // the online lists (Martin, 30 Nov: "Focus WRC", not "WRC")
    year: 2003,
    blurb: 'Markko Märtin 2003 shakedown version · 4WD · 300 bhp · 550 Nm · 6-speed sequential',   // (Martin's words, 29 Nov)
    mass: 1310,                 // the WRC minimum of 1230 kg, which it ran at ("right on the weight limit", crash.net), + driver
    wheelbase: 2.615,
    track: 1.55,                // 1550 front and rear
    height: 1.40,               // 1380 (supercars.net) or 1420 (juwra, rallycars)
    cgFront: 0.45,              // transverse engine in front, but the radiator laid flat in the back, crew sat low and back (crash.net): about 55 % front
    cgHeight: 0.45,             // a works car on tarmac springs: low
    wheelRadius: 0.315,         // 225/630 R18 Michelin on 8 x 18 OZ (rallycars, supercars.net)
    cdA: 0.42 * 2.05,           // the big wing and the 03's aero kit: draggy, as rally cars are
    drive: 'awd',
    // front, centre and rear differentials all active (hydraulic, Pi electronics), 50 : 50 as the base split (rallycars).
    // On tarmac the maps ran the centre a little rearward, so the car turns in on a lift and does not push wide on the
    // power: 45 : 55 here, and the centre sends more back as the fronts start to slip, up to 35 : 65 (estimated)
    rearShare: 0.55, rearShareMax: 0.65,
    grip: 1.2,                  // tarmac rally rubber under 1230 kg (gravel tyres are gravel tyres, as on every car)
    // ...but off the tarmac it is a car built for the gravel (Martin 2026-11-27: a works rally car should be quicker on
    // the stage than the road 22B, which it was not: the same tyres, the same grip). About 300 mm of travel on Reiger
    // dampers keeps the tyres in the gravel over ruts and crests where a road car's skip, and the active diffs put the
    // drive where the grip is: a tenth more grip and traction on gravel, dirt and grass, whichever tyres are on. On
    // paper (tools/car-pace.mjs) that is about 4 % quicker than the 22B on Majoraadi, as it is round Toomemägi
    looseGrip: 1.1,
    abs: 0,                     // none: WRC cars ran without ABS (Martin 2026-11-27, "the focus does not have abs"; it had a tad as the 22B has)
    bonnet: true,               // a hit of 50 km/h or more throws the bonnet up against the windscreen, over 100 km/h it flies off (src/cars/bonnet.js)
    // the pipe comes out under the right of the rear bumper; anti-lag lights it on every lift (smoke.js: the big
    // bangs of engine-sounds.js antilag), the flames a touch bigger than the 22B's (Martin 2026-11-27)
    exhaust: { x: 0.5, y: 0.27, back: 0.66, flame: true, flameSize: 1.3 },
    engine: {
      type: 'ice',
      idle: 1800,               // a hot rally engine's high, lumpy idle (Martin's Goodwood recording of a WRC 04, 27 Nov: about 1820 rpm)
      redline: 7500,            // (no source gives the limit: about where a restricted 2.0 WRC engine's power ends)
      shiftRpm: 7300,
      dragShift: 6000,          // (the drag strip's quickest shift point: its power is flat 4000-6000 and falls past 6500, Martin 2026-12-03)
      brakeDown: 0.9,           // braking into a corner it comes down early and keeps the revs up
      pulses: 2,
      revDrop: 5200,            // a light flywheel and a carbon clutch (rallycars): the revs fall fast
      revCut: 0.04, revCutDrop: 350,
      revCutTopEven: true,      // (in 6th at top speed the limiter holds the speed evenly, Martin 2026-11-28)
      // off the throttle: a 2.0 race engine's friction and pumping through three differentials, about 50 Nm at 6000 rpm
      // (anti-lag cracks the throttle on a lift to keep the turbine spinning, not to drive): a lift tucks the nose in
      brakeTorque: [28, 0.0038],
      // Cosworth-built Duratec R, 1991 cc (84.8 x 88.0 mm), 9.0 : 1, one Garrett TR30R behind the 34 mm restrictor:
      // 550 Nm @ 4000 and 300 bhp (224 kW) @ 6500 (Ford's figures, all sources agree). The restrictor holds the power
      // flat at about 230 kW from 4000 to 6500 rpm, so the torque falls off as the revs rise.
      torque: [[1000, 180], [1500, 270], [2000, 370], [2500, 450], [3000, 515], [3500, 545], [4000, 550], [4500, 490], [5000, 440], [5500, 400], [6000, 365], [6500, 330], [7000, 300], [7500, 270], [7900, 150]],
      // ...and off boost: 2.0 litres at 9 : 1
      turbo: {
        torqueOff: [[1000, 120], [2500, 165], [4000, 190], [5500, 185], [7000, 160], [7900, 120]],
        onRpm: 1500,            // anti-lag: boost from low down...
        fullRpm: 2600,
        spool: 5,               // ...and it comes at once
        keep: 0.1,              // and the turbine is kept spinning on a lift (anti-lag): the boost is back the moment you press again
        dump: 4,
        whistle: 1.0,
        bov: { kind: 'vent', level: 0.6, chunks: 1, flutter: 0.2, shift: 1.2 },
      },
      stallRpm: 4500,           // launch control
      rollStallRpm: 5500,
      converterGain: 1.5,
    },
    // 6-speed Xtrac sequential (all sources; no ratios published, so estimated). Martin 2026-11-27: 1st ran past 70 km/h
    // (it topped out at 80, longer than the road 22B's 66). A rally box's 1st is short, for hairpins and the launch, and
    // the steps close up towards 6th: at 7500 rpm the gears top out at about 63, 88, 113, 140, 170 and 200 km/h (shifted
    // at 7300: 60, 85, 110, 136, 165), the top speed kept where it was. Same 0-100 (3.6 s); a tarmac set, as the grip is.
    gears: [3.2, 2.27, 1.77, 1.43, 1.18, 1.0],
    reverse: 2.8,
    finalDrive: 4.45,
    efficiency: 0.85,           // three differentials
    shiftTime: 0.06,            // a flat-shift sequential: no lift, the cut is a few hundredths
    limiter: null,              // 6th runs out of revs at about 200
    ref: { zeroTo100: 3.6, top: 200, powerKw: 224 },   // (no published 0-100: Ford's 0-60 mph 4.2 s is a gravel figure; tarmac works cars ran about 3.5)
  },
  murcielago: {
    // Lamborghini Murciélago 6.2 (Martin 2026-12-05): the 2001 car, the first of the Audi years. Sources cross-checked:
    // Lamborghini's figures as lambocars.com and Wikipedia give them (dimensions, 580 PS @ 7500, 650 Nm @ 5400, 6192 cc,
    // gear ratios, 245/35 and 335/30 ZR18, 42 : 58 weight), road tests on ferrarichat's list (0-60 mph 3.5 to 3.9 s,
    // the quarter mile 11.5 to 12.3 s at 120 to 124 mph, 330 km/h at Nardo). Estimated and marked so: the rev limit,
    // the torque curve between its two points, the viscous coupling's split under slip.
    tyreWidth: [0.245, 0.335],   // m, front and rear (for the tyre marks)
    id: 'murcielago',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Lamborghini Murciélago',
    short: 'Murciélago',
    tag: 'Murciélago',          // the online lists
    year: 2001,
    blurb: '6.2 V12 · 426 kW (580 PS) · 650 Nm · 6-speed manual, shifted for you · four-wheel drive',
    mass: 1830,                 // 1650 kg dry (Lamborghini), about 1750 at the kerb with fluids, + driver
    wheelbase: 2.665,
    track: 1.665,               // 1635 front / 1695 rear
    height: 1.135,
    cgFront: 0.58,              // V12 behind the cabin, gearbox ahead of it: 42 % front, 58 % rear
    cgHeight: 0.46,
    wheelRadius: 0.329,         // 335/30 ZR18 rear (245/35 ZR18 front, 0.315)
    cdA: 0.33 * 2.05,           // Cd 0.33 with the intakes and the wing out, as it runs at speed
    drive: 'awd',
    // permanent four-wheel drive through a viscous coupling (VT): the fronts take a small share while both axles turn
    // alike and up to about 30 % as the rears run ahead, as Audi gives for the same kind of coupling on the R8 (15 %,
    // and 15 % more almost at once when the rears slip; the 30 : 70 usually quoted for the Murciélago is that second
    // figure). A fixed 30 % (5 Dec) pulled the car straight when floored in a bend, Martin 2026-12-07 on the
    // velodrome; the coupling's working is in physics.js at VC_V
    rearShare: 0.85, rearShareMax: 0.7,
    lsd: [0.25, 0.45],          // limited-slip differentials, 25 % front and 45 % rear (Lamborghini), see LSD_FROM in physics.js
    grip: 1.12,                 // Pirelli P Zero Rosso, 245 front and 335 rear, under 1.8 tonnes
    abs: 0.35,                  // Bosch ABS with the DRP brake split (Lamborghini): a road car's, set as the M3's era of cars
    // that DRP (the rear brakes' share set by the wheels' own slip) with 58 % of the weight on 335 rear tyres: under
    // brakes at speed the fronts are kept to what the rears can balance from 70 km/h on, wholly from 130, as on the
    // LFA (Martin 2026-12-05, after the LFA's: "review the breaking situation with the unreleased murcielago too":
    // the key held and the brakes stamped on brought its tail round in about a second from any speed); under 70 km/h
    // braking into a turn rotates the car as on every other car (90 and 150 at first, moved down with the LFA's)
    brakeKeep: [70, 130],
    // two pipes side by side in the middle of the tail, under the plate: the crackle's flame shows at the left one
    exhaust: { x: 0.11, y: 0.28, back: 0.98, flame: true, twin: true },   // (its two pipes side by side in the middle)
    engine: {
      type: 'ice',
      idle: 900,
      redline: 7700,            // (power peaks at 7500; the limiter is a little past it, estimated)
      shiftRpm: 7500,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 6,                // V12: six firing pulses per revolution
      revDrop: 3600,            // a big flywheel and a twin-plate clutch for 650 Nm: the revs fall slower than the Carrera GT's
      revCut: 0.045, revCutDrop: 450,
      // off the throttle: 6.2 litres of twelve cylinders pumping against shut throttles, their friction and three
      // differentials, about 140 Nm at 6000 rpm: a straight lift from 100 slows it 0.27 g, and lifting in a bend at
      // 60 or 100 eases the tail out, more than on a gentle drag (tools/lift-test.mjs)
      brakeTorque: [70, 0.012],
      // L535 6192 cc 60 degree V12 (87 x 86.6 mm, 10.7 : 1, variable intake and valve timing): 650 Nm @ 5400 and
      // 426 kW (580 PS) @ 7500 (Lamborghini); the shape between them estimated from the dyno sheets' usual form
      torque: [[900, 430], [2000, 520], [3000, 575], [4000, 615], [5000, 645], [5400, 650], [6000, 640], [6500, 618], [7000, 578], [7500, 542], [7700, 520], [8100, 380]],
      stallRpm: 4200,           // a launch slips the clutch high, all four wheels biting
      rollStallRpm: 5200,       // floored on the move the clutch bites higher, like a manual
      converterGain: 1.6,
    },
    // (Martin 2026-12-05: "make the two new cars gearboxes manual, but just shifted automatically in the game": it drives
    // as every engine car does, a manual with the clutch dropped at the start and the revs falling straight to the next
    // gear, the game choosing when to shift)
    // 6-speed manual, 2.941, 2.056, 1.520, 1.179, 1.030, 0.914 and a 2.53 final drive (supercars.net, lambocars.com).
    // On those alone 1st would run to 128 km/h and 6th to 413, and no 3.8 s to 100 comes out of 650 Nm through them:
    // the box sits ahead of the engine and its drive runs back through a reduction of its own that the lists leave out.
    // Taken as 1.22 (estimated) so that 6th meets 330 km/h near the power peak: about 105, 150, 203, 262, 300 and 338
    // km/h at 7700 rpm, 1st carrying it past 100 as on the road tests' launches.
    gears: [2.941, 2.056, 1.52, 1.179, 1.03, 0.914],
    reverse: 2.592,
    finalDrive: 3.09,           // 2.53 x the drop of 1.22 (estimated)
    efficiency: 0.84,           // three differentials and the viscous coupling
    shiftTime: 0.3,
    limiter: null,
    ref: { zeroTo100: 3.8, top: 330, powerKw: 426 },   // Lamborghini's 3.8 s and 330 km/h (Nardo: 330); road tests 0-60 mph 3.5 to 3.9
  },
  e61: {
    // BMW 530d Touring (E61, 2004) in the M Sport trim and on the 19" wheels of the car in Martin's photos (22 Dec
    // 2026: "implement other aspects aswell"), its body a model made for the game in Blender from those photos. BMW's
    // figures: 2993 cc straight six diesel (M57D30TU), 160 kW (218 PS) @ 4000, 500 Nm @ 2000 to 2750; 6-speed
    // automatic; 1775 kg by the EU's rule, which has the driver in it; wheelbase 2886, tracks 1558 / 1581; cd 0.30;
    // 0-100 7.4 s, top 241. Estimated and marked so: the frontal area, the weight split and height of its centre, the
    // torque curve between its points.
    tyreWidth: [0.245, 0.275],   // m, front and rear (for the tyre marks)
    id: 'e61',
    bodyLean: 0.8,   // drawn only: its firmer springs (M Sport) lean and dive a little less than an everyday car's
    name: 'BMW 530d Touring',
    short: '530d Touring',
    tag: '530d',                // the online lists
    year: 2004,
    blurb: 'E61 · 3.0 R6 turbo diesel · 160 kW · 6-speed automatic · rear-wheel drive',
    mass: 1775,                 // the EU's kerb weight, automatic: a driver of 75 kg and the fuel in it
    wheelbase: 2.886,
    track: 1.57,                // 1558 front / 1581 rear
    cgFront: 0.49,              // near enough 50 : 50, a little to the front with nothing in the back (estimated)
    cgHeight: 0.55,             // (estimated)
    wheelRadius: 0.327,         // 245/35 ZR19 front (275/30 ZR19 rear, 0.324)
    cdA: 0.30 * 2.26,           // (the frontal area estimated from its width and height)
    drive: 'rwd',
    tc: 1,                      // DSC: holds the tyres at their grip limit while the wheel is straight
    tcSlip: 2,                  // ...its DTC button pressed: floored on the move the rears may spin up a little
    abs: 0.8,
    dpfSmoke: 0.2,              // black smoke on throttle, a fifth of the Passat's (Martin, 30 Dec 2026: "about 40% of what the passat puts out", then "reduce by 50%")
    exhaust: { x: -0.44, y: 0.29, back: 1.05, twin: true },   // twin tips side by side, on the left
    engine: {
      type: 'ice',
      idle: 700,
      redline: 4700,
      shiftRpm: 4300,
      revDrop: 2600,            // a diesel's heavy flywheel: the revs sink slowly after a lift
      // M57D30TU: 500 Nm @ 2000 to 2750, 160 kW @ 4000 with the variable-vane turbo up to pressure
      torque: [[700, 230], [1000, 290], [1250, 365], [1500, 435], [1750, 480], [2000, 500], [2750, 500], [3000, 480], [3500, 431], [4000, 382], [4300, 338], [4700, 170], [5000, 60]],
      // ...and with no boost, a 3 litre diesel on its own
      turbo: {
        torqueOff: [[700, 185], [1500, 218], [2500, 232], [3500, 215], [4500, 170], [5000, 60]],
        onRpm: 1100,            // the variable vanes build boost from just over idle...
        fullRpm: 1850,          // ...and are at full boost from here
        spool: 2.4,             // quicker than the Passat's old turbo, a short wait all the same
        dump: 6,
        // (a real one has no valve and only breathes off; Martin, 22 Dec 2026: "please add blowoff sound too": a dump
        // valve as people fit to tuned ones, often after a stu-tu-tu of surge, and lighter on the automatic's upshifts)
        bov: { kind: 'recirc', level: 0.9, flutter: 0.6, shift: 0.8 },
      },
      stallRpm: 2100,
      converterGain: 1.7,
    },
    gears: [4.17, 2.34, 1.52, 1.14, 0.87, 0.69],
    reverse: 3.4,
    finalDrive: 2.56,
    efficiency: 0.9,
    shiftTime: 0.28,
    limiter: null,
    ref: { zeroTo100: 7.4, top: 241, powerKw: 160 },
  },
  gt3rs: {
    // Porsche 911 GT3 RS (992, model year 2023; Martin 2026-12-06: "lets build the car 2023 porsche 911 gt3 rs", "the
    // target car", stock and on its own tyres). Porsche's technical data: 4.0 litre flat six, 386 kW (525 PS) @ 8500,
    // 465 Nm @ 6300, 9000 rpm; 7-speed PDK 3.75 / 2.38 / 1.72 / 1.34 / 1.11 / 0.96 / 0.84 on 4.27 (the GT3's gears, a
    // shorter final drive); DIN 1450 kg, 4572 x 1900 x 1322 mm, wheelbase 2457; 275/35 ZR20 + 335/30 ZR21 Michelin
    // Pilot Sport Cup 2 (Pirelli P Zero Trofeo R and Corsa as options); Cd 0.39 (cd x A 0.862); downforce 409 kg at 200
    // km/h and 860 kg at 285 in the road setting; 0-100 3.2 s, top 296. Estimated and marked so: the torque curve
    // between its two points, the weight split and height of its centre, the grip.
    tyreWidth: [0.275, 0.335],   // m, front and rear (for the tyre marks)
    id: 'gt3rs',
    bodyLean: 0.6,   // drawn only: the body shows this much of its dive, squat and roll (Martin 30 Nov), the physics as before
    name: 'Porsche 911 GT3 RS',
    short: 'GT3 RS',
    tag: 'GT3 RS',              // the online lists
    year: 2023,
    blurb: '4.0 flat six · 386 kW · 9000 rpm · 7-speed PDK · 860 kg of downforce',
    mass: 1525,                 // DIN 1450 kg + driver
    wheelbase: 2.457,
    track: 1.606,               // (Porsche gives none for the RS: the GT3's 1584 / 1550 widened as the RS's bodywork is)
    cgFront: 0.6,               // the flat six behind the rear axle: about 40 % front, 60 % rear (estimated)
    cgHeight: 0.45,             // (estimated)
    wheelRadius: 0.367,         // 335/30 ZR21 rear (275/35 ZR20 front, 0.350)
    cdA: 0.862,                 // Porsche's own cd x A: it tops out at 296 as the real one, on drag
    drive: 'rwd',
    // Cup 2 tyres, wide, under a light car: 1.26 on its own (an estimate, the GT3's 1.24 a step up) and then x 1.1 with
    // its brakes and the steering's limit (lockG) as well, the real car's grip on real road tyres being more than the
    // game's (Martin 2026-12-06: "lets go perhaps with 1.1 for the rs": Audru in about 1:25 against the Carrera GT's
    // 1:32.8, 8.4 % behind, as the two are at the Nordschleife, 6:49 and 7:30)
    grip: 1.386,
    brakeG: 1.155,              // (1.05 x 1.1)
    lockG: 1.375,               // (1.25 x 1.1)
    // its wing and floor (Porsche: 409 kg at 200 km/h, 860 kg at 285, in N per (m/s)^2): on the tyres as weight is, so
    // it corners and brakes harder the faster it goes; physics.js aeroDown, and the server's check knows it
    aeroDown: (860 * 9.81) / (285 / 3.6) ** 2,
    tc: 1,                      // traction control: holds the tyres at their grip limit while the wheel is straight
    tcSlip: 2,                  // ...but floored on the move it lets them spin up a little first
    abs: 0.2,                   // a touch of anti-lock, as the other sports cars
    // its stability control (PSM) under brakes at speed, as on the LFA and the Murciélago: the fronts kept to what the
    // rears can balance from 70 km/h, wholly from 130, so the key held and the brakes stamped on do not bring the tail round
    brakeKeep: [70, 130],
    exhaust: { x: 0.075, y: 0.32, back: 1.0, flame: true, twin: true },   // its two big tips side by side in the middle of the diffuser
    engine: {
      type: 'ice',
      idle: 900,
      redline: 9000,
      shiftRpm: 8900,
      brakeDown: 0.86,          // braking into a corner it comes down early and keeps the revs up
      pulses: 3,                // flat six: three firing pulses per revolution
      revDrop: 6000,            // light flywheel, dry sump, titanium rods: the revs fall almost as quickly as the LFA's
      revCut: 0.04, revCutDrop: 400,
      // off the throttle: 4 litres of six cylinders at 13.3 : 1, about 55 Nm at 6000 rpm (an estimate)
      brakeTorque: [30, 0.004],
      // 4.0 litre flat six (102 x 81.5 mm, individual throttles): 465 Nm @ 6300, 386 kW @ 8500 (Porsche); the shape
      // between them estimated from the 992 GT3's published curve
      torque: [[900, 300], [2000, 335], [3000, 375], [4000, 405], [5000, 436], [6300, 465], [7000, 461], [8000, 446], [8500, 434], [9000, 405], [9400, 300]],
      stallRpm: 4200,           // (a launch slips the clutch high, so it pulls clear of the bog)
      rollStallRpm: 5600,       // floored on the move the clutch bites higher
      converterGain: 1.6,
    },
    gears: [3.75, 2.38, 1.72, 1.34, 1.11, 0.96, 0.84],
    reverse: 3.42,
    finalDrive: 4.27,
    efficiency: 0.88,
    shiftTime: 0.1,             // PDK: the next gear is already in (the physics' own change takes its least)
    limiter: null,
    ref: { zeroTo100: 3.2, top: 296, powerKw: 386 },
  },
  rocket: {
    // 2028 Tesla Roadster Rocket (Martin 2026-11-25): drives like the Roadster Performance (0-100 km/h in 1.6 s on
    // four underbody suction fans), plus ten cold-gas thrusters fed from one tank: BOOST and the kickflip
    // jump, see thrust.js. Tesla has published neither mass, power nor size: those are estimates, and the
    // wheelbase, track and size are the stand-in body's until the scanned one arrives.
    tyreWidth: [0.245, 0.325],   // m, front and rear (for the tyre marks)
    id: 'rocket',
    name: 'Tesla Roadster Rocket',
    short: 'Roadster Rocket',
    tag: 'Rocket',
    year: 2028,
    blurb: 'two electric motors · 4 suction fans · 10 cold-gas thrusters · not road-legal',
    mass: 2100,                 // estimate, with driver and both gas tanks full (Martin 25 Nov: 250 kg on the first 1950, "some data predicts it being higher"; 26 Nov: "reduce tesla weight again, by 100kg")
    wheelbase: 2.65,
    track: 1.64,
    cgFront: 0.52,
    cgHeight: 0.42,             // battery in the floor
    wheelRadius: 0.34,          // (the drive's rolling radius, kept with Martin's figures; the drawn tyres are 0.341 front, 0.369 rear since 27 Nov)
    cdA: 0.31 * 1.95,
    // Rear-wheel drive: two motors, both on the rear axle (the production car revealed in 2026: Top Gear, "two motors,
    // both nestled in-board on the rear axle ... All are rear-wheel drive only"; Martin 27 Nov, "something tells its
    // rwd"). It was AWD, one motor in front and two behind, as announced in 2017.
    drive: 'rwd',
    // A light traction control, the same on a straight as in a bend (tcEven; Martin 27 Nov: "if i floor it, it would not
    // kick the tail out much", "what about rwd with a bit of traction control?", then "straight line does not need full
    // traction control. thats the best part when the back steps out a bit. lets try it constant"; then "lets try 70% up to
    // 90kmh and move gradually to 90% by 120kmh"): tcBend of its strength up to 90 km/h, rising to tcHigh by 120 (with
    // the fans off to all of it, from 60 to 120 km/h). It still launches straight, and below 40 km/h floored it lets the
    // tyres spin as every car's does (donuts, drifts).
    tc: 1, tcSlip: 1.5, tcBend: 0.7, tcHigh: 0.9, tcEven: true,
    // Reverse (Martin 27 Nov: "when reversing with the rocket let it not redline instantly"): its thousand kW spun the
    // rear tyres at 30 m/s and the motor to 8,600 rpm from a standstill. In reverse the traction control is all on and
    // the motors give at most reverseG of the car's weight, as a road car's reverse: 0-30 km/h backwards in about 2 s.
    reverseG: 0.45,
    grip: 1.2,
    // suction fans: this much more weight on the tyres (N) at any speed, with no more mass to move
    // (12 kN gave Tesla's 1.6 s at the first 1950 kg. With the 250 kg added the fans were made 16 kN to keep that
    // figure, which also made the car brake and corner harder than before. Martin 26 Nov: the weight was meant "to
    // reduce the insane acceleration, braking and cornering power", so the fans are 12 kN again and the weight
    // counts: 0-100 in 1.72 s, 22 m from 100, about 1.87 g in a bend. squat: the body ducks and dives this much of
    // what other cars' do; 0.5 until then, "ducks and dives also quite a bit". At the 2100 kg of later that day:
    // 1.67 s, 21.5 m, 1.9 g)
    fanDown: 12000, squat: 0.3,
    // (launch suction: floored, the wheel straight and the car rolling straight, the fans suck 3.3 times as hard, about
    // twice the car's weight, up to 40 km/h and back to 12 kN by 60; the least turn of the wheel and they are back at once.
    // Martin 27 Nov: "if you add for straight line launch a lot more suction from the fans up to lets say 40kmh". Two
    // rear tyres then hold 1000 kW for 1.9 s to 100, 1.7 with a foot of rollout as Tesla times it, and still spin up)
    fanLaunch: 3.3,
    // lean: the body rolls this much of what other cars' do in a bend (Martin 27 Nov: "when cornering car leans over a
    // lot, I think there should be a lot less roll side to side": 6 degrees at 1 g, 11 at its 1.9 g; now 2 and 3.5)
    lean: 0.3,
    // cold-gas thrusters (N, all the nozzles of a kind together): 4 at the tail, 4 under the corners (a lift-off and
    // a landing burn of 3.3 g), 2 at the nose that turn it. gasKg: the air in the two tanks when full (600 litres at
    // about 380 bar), which the car is lighter by when they are empty. The tail's push: 45 kN, for 0.64 s to 100 on
    // THRUST and the gas pedal with a foot of rollout as Tesla times it, 0.8 s from a standstill (Martin 27 Nov: "keep
    // the fans, but reduce the overall level of boost on all speeds so that the 0-100 would be 0.64 with rollout").
    // It was 80 kN: 0.42 s.
    thrusters: { rear: 45000, down: 72000, yaw: 20000, gasKg: 250 },
    engine: {
      type: 'ev',
      maxPowerKw: 1000,
      maxWheelForce: 44000,
      maxRpm: 20000,
      // lifting off slows it as a Tesla on its standard setting does, about 0.2 g; the kW is an estimate
      regenG: 0.2, regenKw: 200,
    },
    gears: [9.0],
    reverse: 9.0,
    finalDrive: 1.0,
    efficiency: 0.93,
    shiftTime: 0,
    // Top speeds (Martin 27 Nov: "no thrust, fan on: maximum capped to 376 / no thrust, fan off: maximum capped to 391 /
    // thrust on, fan off: maximum 405 / thrust on, fan on: maximum 387", the 405 an easter egg said nowhere; 389 and 405
    // on the motors from 26 Nov). The motors' push meets the air's about 1.7 km/h under the limiter (with the fade
    // below), so each limiter stands that much over the figure the car reaches. thrustTop: with THRUST held (thrust.js).
    limiter: 377.5, limiterNoFans: 392.7, thrustTop: 387, thrustTopNoFans: 405,
    // The last of its top speed comes slowly (Martin 27 Nov: "let the top speed of the rocket come a little bit slower in
    // the last 15-20 kmh. currently it cuts off abruptly"): over the last topEase km/h the motors give less and less, to
    // topEaseK of their push at the limit, so the pull fades from about 0.2 g to nothing instead of stopping dead.
    // (the last 8 km/h to its top on the motors took 1.1 s and then 2.6 s)
    topEase: 18, topEaseK: 0.65,
    abs: 0.5,
    ref: { zeroTo100: 1.9, top: 387, powerKw: 1000 },   // (Tesla gives no figure without the thrusters; Top Gear guesses under 2 s to 60 mph. 1.9 s from a standstill, 1.7 s with a foot of rollout as Tesla times its cars (Martin 27 Nov), on the launch suction, fanLaunch; 2.6 s without it)
  },
  bus: {
    tyreWidth: [0.275, 0.55],   // m, front and rear (twin tyres at the back) for the tyre marks
    id: 'bus',
    name: 'Scania Citywide LF CNG',
    short: 'Citywide',
    tag: 'Liinibuss',                // the online lists (Martin, 2026-11-23)
    year: 2019,
    blurb: 'GoBus line 8 · OC09 9.3 R5 CNG · 206 kW · 6-speed automatic · rear-wheel drive',
    mass: 13200,                // about 11.6 t empty, plus driver, a full load of gas and some 20 passengers
    wheelbase: 5.95,
    track: 1.98,                // 2.1 m front, 1.86 m between the rear twin pairs
    cgFront: 0.62,              // the engine and gas tanks sit at the back: about 38 % on the front axle
    cgHeight: 1.15,             // gas cylinders on the roof
    wheelRadius: 0.478,         // 275/70 R22.5
    cdA: 0.65 * 7.6,
    drive: 'rwd',
    grip: 0.72,                 // hard, long-life bus tyres carrying 6 tonnes an axle
    abs: 1,                     // EBS with ABS
    brakeG: 0.72,               // a bus stops at about 0.7 g at best
    airBrakes: true,            // (they hiss when it comes to a stop)
    halfLen: 6.0, halfWid: 1.3, // (12 m by 2.55 m: far bigger than the wheelbase and track suggest)
    cam: { dist: 8.5, up: 3.8, look: 1.3, menu: 9.5, menuUp: 1.4, menuLook: 1.2 },   // chase and menu camera, further out; the chase eye 6 m up so the road shows over the roof (Martin, 2026-11-23)
    engine: {
      type: 'ice',
      idle: 600,
      redline: 2200,
      shiftRpm: 1950,
      pulses: 2.5,              // five cylinders
      revDrop: 900,             // a heavy flywheel: the revs fall slowly
      // OC09 101 (Euro 6, 280 hp CNG): 1350 Nm @ 1100-1400 rpm, 206 kW @ 1900
      torque: [[600, 800], [1000, 1250], [1100, 1350], [1400, 1350], [1600, 1270], [1900, 1035], [2100, 930], [2300, 600]],
      turbo: {
        torqueOff: [[600, 650], [1000, 820], [1400, 880], [1900, 760], [2300, 500]],
        onRpm: 750,
        fullRpm: 1150,
        spool: 2.4,
        dump: 6,
        whistle: 0.35,
        bov: { kind: 'recirc', level: 0.5, flutter: 0, shift: 0 },   // an automatic: no lift, so no blow-off on its upshifts
      },
      stallRpm: 1300,           // torque converter
      converterGain: 1.6,
    },
    // ZF EcoLife 6AP1200B
    gears: [3.364, 1.909, 1.421, 1.0, 0.72, 0.615],
    reverse: 4.4,
    finalDrive: 5.74,
    efficiency: 0.8,            // (the retarder and the gearbox's oil pumps take their share)
    shiftTime: 0.45,
    limiter: null,              // no 80 km/h governor: the gearing and the redline set the top speed
    ref: { zeroTo50: 10.5, top: 112, powerKw: 206 },  // (no factory 0-50: a typical figure for a lightly loaded 12 m bus; top: 2200 rpm in sixth with no governor)
  },
};

// The handbrake on every four-wheel-drive car, electric ones too, opens the centre coupling as on a WRC car
// (Martin 2026-11-26): the rear wheels lock and the engine or front motor keeps driving the fronts. Nothing to set
// per car: it follows drive: 'awd' (`open` in substep, physics.js). It replaced the handbrake clutch
// (engine.hbRevs, 22 Nov), which took the drive off all four wheels.

export const CAR_ORDER = ['w201', 'audi200', 'passat', 'crv', 'enyaq', 'rav4', 'mazda6', 'e61', 'bz4x', 'm3', 'impreza', 'focus', 'f40', 'cgt', 'lfa', 'murcielago', 'gt3rs', 'rocket', 'bus'];

// Cars nobody is shown yet (Martin 2026-11-25: the Rocket is hidden from all until he says): not in the garage,
// not on the lap board, not accepted by the server. Stealth mode (?off=100, src/net/stealth.js) drives them.
// (the Rocket live for everyone since 27 Nov, the Focus WRC since 30 Nov, Martin: "its perfect now. Lets
// launch it for all players now!"; the Lexus LFA hidden from 5 Dec, live since 6 Dec, Martin: "lets release the lfa
// perhaps? delete laps and put it live": the server held no lap, drag time or replay of it, and a browser that drove
// it in stealth forgets its own once, src/race/forget.js)
// (the Murciélago hidden from 5 Dec, live since 8 Dec, Martin: "do the perf and lets release the car after all looks
// good!": the server held nothing of it, and a stealth browser forgets its own once, as for the LFA)
// (the 911 GT3 RS hidden from 6 Dec, live since 20 Dec 2026, Martin: "launch also the 911 gt3 rs": the same way)
// (the BMW 530d Touring from 22 Dec only on a page with ?fin=1, live since 26 Dec 2026 with Finland, Martin: "switch all
// FIN=1 additions ... live!": Finland's two rooms, which alone had taken it, were cleared that evening)
export const HIDDEN_CARS = [];
// ...and of those, the ones a page of Finland's launch key (src/city.js FIN_FLAG) shows and drives, in every city it opens:
// Finland's two rooms take such a car as any other, the other cities' do not know it (the others see a 190E there, and no
// lap of it goes on their boards). None now.
export const FIN_CARS = [];
export const carHidden = (id, fin) => HIDDEN_CARS.includes(id) && !(fin && FIN_CARS.includes(id));

// The garage menu shows these side by side, each as a stack the player slides through.
export const CAR_GROUPS = [
  { name: 'EVERYDAY', ids: ['passat', 'crv', 'mazda6', 'rav4'] },
  { name: 'ELECTRIC', ids: ['enyaq', 'bz4x', 'rocket'] },
  { name: 'PERFORMANCE', ids: ['f40', 'm3', 'cgt', 'lfa', 'impreza', 'focus', 'murcielago', 'gt3rs'] },
  { name: 'LOCAL HEROES', ids: ['w201', 'audi200', 'e61', 'bus'] },   // the old Merc, the Audi wagon, the 530d (Martin, 27 Dec 2026) and the line 8 bus
];
