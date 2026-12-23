// A clock that only moves when the film says so, and the same random numbers every time.
(() => {
  const real = performance.now.bind(performance); window.__clock = { held: false, t: 0 };
  performance.now = () => window.__clock.held ? window.__clock.t : real();
  let s = 20261; Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
})();
