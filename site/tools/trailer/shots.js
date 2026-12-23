// The cut of the trailer. Times in seconds; the music runs at 120 beats a minute, so every cut lands on a beat (0.5 s).
export const FPS = 60, END = 19.5;
const T = Math.PI * 2;
// Each shot drifts from pose a to pose b. x, y: place on screen as a share of its size (0 is the middle); s: size; open: taken apart.
// env: strength of the studio light, turn: where that light stands. star: x, y, size. bg: [night, dunes, day, brightness]. tr: seconds of the move into the shot.
export const SHOTS = [
  { at: 0, name: 'back', a: { yaw: -3.72, pitch: .16, roll: -.30, x: .33, y: -.52, s: 3.5, open: 0, env: .12, turn: -1.6 }, b: { yaw: -3.36, pitch: .08, roll: -.20, x: .29, y: -.40, s: 3.1, open: 0, env: 1.0, turn: .5 }, star: [0, 0, 0], bg: [0, .5, 0, .35] },
  { at: 2, tr: .9, name: 'reveal', a: { yaw: -.50, pitch: .08, roll: .04, x: .20, y: 0, s: 1.18, open: 0, env: 1.15, turn: 0 }, b: { yaw: -.34, pitch: .05, roll: .025, x: .20, y: 0, s: 1.24, open: 0, env: 1.15, turn: .35 }, star: [-.355, .245, .62], bg: [1, 0, 0, 1] },
  { at: 4, tr: .6, name: 'photo', a: { yaw: .46, pitch: .06, roll: -.05, x: -.21, y: -.02, s: 1.32, open: 0, env: 1.1, turn: .4 }, b: { yaw: .32, pitch: .03, roll: -.03, x: -.21, y: -.02, s: 1.42, open: 0, env: 1.1, turn: .7 }, star: [0, 0, 0], bg: [1, 0, 0, .9] },
  { at: 5.5, tr: .55, name: 'questions', a: { yaw: -.40, pitch: .04, roll: .03, x: .21, y: -.05, s: 1.42, open: 0, env: 1.1, turn: .2 }, b: { yaw: -.28, pitch: .03, roll: .02, x: .21, y: -.05, s: 1.48, open: 0, env: 1.1, turn: 0 }, star: [0, 0, 0], bg: [1, 0, 0, .9] },
  { at: 7, tr: .6, name: 'analyzing', a: { yaw: .26, pitch: .02, roll: -.02, x: -.20, y: -.20, s: 1.85, open: 0, env: .95, turn: .3 }, b: { yaw: .10, pitch: 0, roll: 0, x: -.20, y: -.225, s: 2.02, open: 0, env: .95, turn: .5 }, star: [0, 0, 0], bg: [.4, .5, 0, .75] },
  { at: 8.5, tr: .6, name: 'result', a: { yaw: -.36, pitch: .04, roll: .025, x: .21, y: -.17, s: 1.62, open: 0, env: 1.1, turn: .5 }, b: { yaw: -.22, pitch: .02, roll: .015, x: .21, y: -.15, s: 1.70, open: 0, env: 1.1, turn: .1 }, star: [.415, .30, 1.0], bg: [1, 0, 0, 1] },
  { at: 10.5, tr: .55, name: 'clinics', a: { yaw: .44, pitch: .07, roll: -.04, x: -.21, y: -.12, s: 1.52, open: 0, env: 1.1, turn: .2 }, b: { yaw: .30, pitch: .04, roll: -.025, x: -.21, y: -.10, s: 1.60, open: 0, env: 1.1, turn: .5 }, star: [0, 0, 0], bg: [1, 0, 0, .95] },
  { at: 12, tr: .7, name: 'languages', a: { yaw: -.40 - T, pitch: .05, roll: .03, x: .20, y: 0, s: 1.26, open: 0, env: 1.35, turn: 0 }, b: { yaw: -.26 - T, pitch: .03, roll: .02, x: .20, y: 0, s: 1.32, open: 0, env: 1.35, turn: .3 }, star: [0, 0, 0], bg: [0, 0, 1, 1] },
  { at: 13.5, tr: .9, name: 'numbers', a: { yaw: -.90 - T, pitch: .22, roll: 0, x: .245, y: -.01, s: .90, open: 1, env: 1.15, turn: .2 }, b: { yaw: -1.08 - T, pitch: .17, roll: 0, x: .245, y: -.01, s: .94, open: 1.05, env: 1.15, turn: .7 }, star: [0, 0, 0], bg: [0, .8, 0, .7] },
  { at: 16.5, tr: .9, name: 'end', a: { yaw: .44 - T, pitch: .05, roll: -.03, x: -.17, y: 0, s: 1.10, open: 0, env: 1.15, turn: .2 }, b: { yaw: .30 - T, pitch: .03, roll: -.02, x: -.17, y: 0, s: 1.14, open: 0, env: 1.15, turn: .7 }, star: [.055, .235, .62], bg: [1, 0, 0, 1] },
];
// What a finger does on the phone, in the real app's own screens.
export const ACTS = app => [
  [3.55, () => tap(app, 593, 2154)],
  [3.80, () => app.go('camera')],
  [4.90, () => tap(app, 593, 2307)],
  [5.00, () => { app.shot = 'A'; app.answers = {}; app.flash = performance.now(); app.dirty = true; }],
  [5.06, () => app.go('review_A_cam', 'fade')],
  [5.60, () => app.go('questions')],
  [6.12, () => { tap(app, 704, 811); app.act('q0:1'); }],
  [6.37, () => { tap(app, 191, 1357); app.act('q1:0'); }],
  [6.62, () => { tap(app, 191, 1735); app.act('q2:0'); }],
  [6.92, () => app.go('analyzing')],
  [8.48, () => { app.keepResult('A'); return app.go('result_A'); }],
  [10.42, () => app.go('clinics')],
  [11.98, () => { app.theme = 'light'; return app.go('home', 'fade'); }],
  [12.54, () => { app.lang = 'ms'; return app.relook(); }],
  [13.00, () => { app.lang = 'zh'; return app.relook(); }],
  [13.60, () => { app.theme = 'dark'; app.lang = 'en'; return app.go('home', 'fade'); }],
  [16.60, () => app.go('welcome', 'fade')],
];
const tap = (app, x, y) => { app.ripple = { x, y, t0: performance.now() }; app.dirty = true; };
// Scrolling inside the phone: from, to, pixels.
export const SCROLLS = [[9.55, 10.35, 760], [11.05, 11.9, 640]];
export const SCAN = [7.05, 8.42];                       // the ring fills between these times
// Words. x: left edge, y: middle of the first line; from and to: when they are on screen.
const L = 150, R = 1050;
export const WORDS = [
  { from: .35, to: 1.72, x: L, y: 540, title: ['Something', 'on your skin?'], size: 112 },
  { from: 2.42, to: 3.74, x: L, y: 470, title: ['Lumis'], size: 190, sub: ['A skin-screening aid for Malaysia'], gap: 150 },
  { from: 4.2, to: 5.3, x: R, y: 540, title: ['Take', 'one photo'], size: 124 },
  { from: 5.72, to: 6.78, x: L, y: 540, title: ['Answer three', 'questions'], size: 124 },
  { from: 7.2, to: 8.28, x: R + 60, y: 500, title: ['Two AIs', 'check it'], size: 124, sub: ['in seconds'] },
  { from: 8.72, to: 10.28, x: L, y: 470, title: ['See the', 'closest match'], size: 124, sub: ['of five skin conditions,', 'and how sure Lumis is'] },
  { from: 10.68, to: 11.76, x: R, y: 470, title: ['Find a', 'dermatologist'], size: 124, sub: ['the nearest of 73 places', 'in the Klang Valley'] },
  { from: 12.14, to: 12.50, x: L, y: 500, title: ['English'], size: 170, ink: '#1C1B3A', snap: 1 },
  { from: 12.56, to: 12.96, x: L, y: 500, title: ['Melayu'], size: 170, ink: '#1C1B3A', snap: 1 },
  { from: 13.02, to: 13.42, x: L, y: 500, title: ['中文'], size: 170, ink: '#1C1B3A', snap: 1 },
  { from: 12.2, to: 13.36, x: L + 6, y: 660, title: [], sub: ['Three languages, dark and light'], subInk: '#4C46D1', gap: 0 },
  { from: 17.02, to: 99, x: 1010, y: 470, title: ['Lumis'], size: 190, sub: ['zans.lol/lumis'], subInk: '#C9C6FF', subSize: 46, gap: 150 },
  { from: 17.35, to: 99, x: 1016, y: 740, title: [], sub: ['A screening aid, not a medical diagnosis'], subInk: '#A6A8C6', subSize: 27, gap: 0 },
  { from: 17.35, to: 99, x: 1016, y: 1022, title: [], sub: ['Sample skin photo: SCIN dataset (Ward et al., 2024), cropped and resized'], subInk: '#7C7EA3', subSize: 19, gap: 0 },
];
export const STATS = [
  { from: 13.85, value: 69.4, digits: 1, unit: '%', label: 'right on 121 unseen phone photos', y: 270 },
  { from: 14.1, value: 4.1, digits: 1, unit: ' s', label: 'for a full screening', y: 540 },
  { from: 14.35, value: 91.8, digits: 1, unit: ' / 100', label: 'for usability, scored by 21 people', y: 810 },
];
export const STATS_TO = 16.24;
