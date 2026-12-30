// The app on the 3D phone's screen. Every picture is the real Lumis app, drawn by its own code (site/tools/app_screens),
// in three languages and both themes; screens.json says where each button is. This file adds what moves: scrolling,
// switches, dialogs, the answers a person taps, history, and the two results the real model gave for the two sample photos.
export const W = 1186, H = 2559;
// Two small things Safari lacked before versions 15.4 and 16.
if (!Array.prototype.at) Object.defineProperty(Array.prototype, 'at', { value(i) { return this[i < 0 ? this.length + i : i]; }, configurable: true, writable: true });
CanvasRenderingContext2D.prototype.roundRect ||= function (x, y, w, h, r = 0) {
  const [a, b, c, d] = (Array.isArray(r) ? r : [r, r, r, r]).map(k => Math.min(k, w / 2, h / 2));
  this.moveTo(x + a, y); this.arcTo(x + w, y, x + w, y + h, b); this.arcTo(x + w, y + h, x, y + h, c); this.arcTo(x, y + h, x, y, d); this.arcTo(x, y, x + w, y, a); this.closePath();
};
const STATUS = 118, GAP = 30, ANALYSIS = 4100;          // a screening took 4.10 s on the live server (median)
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, darkNow = matchMedia('(prefers-color-scheme: dark)');
const ease = t => 1 - Math.pow(1 - t, 3), clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export const NAMES = {
  welcome: 'Welcome', login: 'Log in', consent: 'Consent', consent_view: 'Consent text', create_account: 'Create account', check_email: 'Email code', home: 'Home',
  start: 'What are you checking?', nothing_visible: 'Nothing visible', camera: 'Camera', camera_front: 'Front camera', review: 'Check your photo', questions: 'Questions',
  analyzing: 'Analyzing', result_A: 'Result, High', result_B: 'Result, Low', pdf: "Doctor's PDF", problem: 'No skin detected', clinics: 'Dermatologists', map: 'Map',
  history: 'History', conditions: 'Conditions', condition: 'About a condition', settings: 'Settings',
};
const nameOf = id => NAMES[id] || NAMES[id.replace(/_h$/, '')] || NAMES[id.split('_')[0]] || id;
const PDF_ANSWERS = [[1172, ['Less than a week', '1 to 4 weeks', 'More than a month']], [1217, ['Yes', 'No']], [1285, ['Yes', 'No']]];   // rows on the 2000-wide page
const TOAST = { call: 'On a real phone, this calls the clinic.', maps: 'On a real phone, this opens directions in the maps app.', web: "On a real phone, this opens the clinic's website." };

export class PhoneApp {
  constructor(base, onChange) {
    this.base = `${base}assets/app/`; this.onChange = onChange;
    this.canvas = Object.assign(document.createElement('canvas'), { width: W, height: H }); this.g = this.canvas.getContext('2d');
    this.snap = Object.assign(document.createElement('canvas'), { width: W, height: H });
    this.images = new Map(); this.view = { id: 'welcome', scroll: 0 }; this.stack = []; this.theme = 'dark'; this.lang = 'en';
    this.move = this.sheet = this.ripple = this.toast = null; this.flash = this.hint = this.speed = this.barAt = 0; this.dirty = true; this.lastDraw = 0;
    this.reset();
    darkNow.addEventListener('change', () => { if (this.theme === 'auto') this.relook(); });
  }
  reset() { this.history = []; this.saved = {}; this.answers = {}; this.ticks = new Set(); this.photos = this.location = true; this.filter = 0; this.shot = 'A'; }

  // ---------------------------------------------------------------- pictures
  get look() {
    const l = this.lang === 'auto' ? (['ms', 'zh'].find(x => navigator.language.startsWith(x)) || 'en') : this.lang;
    return `${l}_${this.theme === 'auto' ? (darkNow.matches ? 'dark' : 'light') : this.theme}`;
  }
  async init() { this.map = await (await fetch(`${this.base}screens.json`)).json(); await this.ready('welcome'); }
  pic(id = this.view.id) {
    if (id === 'home') return this.history[0] ? `home_${this.history[0]}` : 'home';
    if (id === 'history') return this.history.length ? `history_${this.history.join('')}` : 'history';
    if (id === 'clinics') return !this.location ? 'clinics_az' : this.filter ? `clinics_${this.filter}` : 'clinics';
    if (id === 'analyzing') return performance.now() - (this.since || 0) > ANALYSIS * .5 ? 'analyzing_2' : 'analyzing_1';
    return id;
  }
  info(id) { return this.map[this.look].screens[this.pic(id)]; }
  patch(name) { return this.map[this.look].patches[name]; }
  file(name) { const m = this.map[this.look], e = m.screens[name] || m.patches[name]; return e ? `${e.src || this.look}/${name}` : name; }

  load(name) {
    const f = this.file(name); let r = this.images.get(f);
    if (r) { this.images.delete(f); this.images.set(f, r); return r.wait; }      // newest last
    r = {}; this.images.set(f, r);
    const im = new Image(); im.src = `${this.base}${f}.webp`;
    r.wait = im.decode().then(() => {
      const s = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); s.canvas.width = 2; s.canvas.height = 1;
      s.drawImage(im, 8, 30, 1, 1, 0, 0, 1, 1); s.drawImage(im, 8, im.height - 3, 1, 1, 1, 0, 1, 1);
      const d = s.getImageData(0, 0, 2, 1).data;
      Object.assign(r, { im, top: `rgb(${d[0]},${d[1]},${d[2]})`, end: `rgb(${d[4]},${d[5]},${d[6]})`, light: d[0] + d[1] + d[2] > 380 }); this.dirty = true;
    }).catch(() => { this.images.delete(f); });
    if (this.images.size > 70) this.images.delete(this.images.keys().next().value);
    return r.wait;
  }
  got(name) { const r = this.images.get(this.file(name)); return r?.im ? r : null; }

  /** Everything a screen can show, so that nothing pops in late. */
  needs(id) {
    const all = [this.pic(id)], p = this.map[this.look].patches;
    if (id === 'analyzing') all.push('analyzing_1', 'analyzing_2');
    if (id === 'consent') all.push(...Object.keys(p).filter(n => n.startsWith('consent_')));
    if (id === 'questions') all.push(...Object.keys(p).filter(n => /^q\d_/.test(n)));
    if (id === 'settings') all.push('theme_auto', 'lang_auto', 'switch_photos', 'switch_location', 'dialog_delete_account');
    if (id === 'welcome') all.push('sheet_language');
    if (id === 'clinics' && !this.location) all.push('dialog_location');
    if (/^result_.(_h)?$/.test(id)) all.push(...Object.keys(p).filter(n => n.startsWith('answer')), ...(id.endsWith('_h') ? ['dialog_delete'] : []));
    if (id.startsWith('pdf_')) return [`report_${id[4]}`];
    return all;
  }
  /** Waits for the screen itself. Its switches and dialogs follow by themselves, so a slow connection never holds up a tap. */
  ready(id) {
    const all = this.needs(id).map(n => this.load(n)), k = id.match(/^result_(.)/)?.[1];
    return k && Object.keys(this.saved[k] || {}).length ? Promise.all(all) : all[0];
  }

  // ---------------------------------------------------------------- moving between screens
  freeze() { this.snap.getContext('2d').drawImage(this.canvas, 0, 0); }
  /** how: push, back, fade. A push remembers where it came from. */
  async go(id, how = 'push', { keep = false, scroll = 0 } = {}) {
    const token = this.token = {};
    if (id === 'analyzing') this.since = performance.now();
    await this.ready(id);
    if (this.token !== token) return;                    // something newer was asked for while this one loaded
    if (!this.dirty || this.lastDraw) this.freeze();
    if (how === 'push' && !keep) this.stack.push(this.view);
    this.move = { how, t0: performance.now() }; this.sheet = null; this.speed = 0;
    this.view = { id, scroll }; this.view.scroll = clamp(scroll, 0, this.room()); this.dirty = true;
    if (id === 'analyzing') this.since = performance.now();
    this.onChange(id, nameOf(id));
    for (const t of this.taps()) if (this.map[this.look].screens[t[4]]) this.load(t[4]);
  }
  back() { const v = this.stack.pop(); this.go(v ? v.id : this.view.id === 'welcome' ? 'welcome' : 'home', 'back', { scroll: v?.scroll }); }
  home() { this.stack = []; this.go('home', 'back'); }

  /** Opens a screen from outside the phone (the story, the gallery of screens). "#x" after an id scrolls to a part of it. */
  open(id) {
    if (!this.map) return;                                // still loading: main.js opens the current screen once ready
    const [name, part] = id.split('#');
    this.stack = name === 'welcome' ? [] : /^(login|consent|create_account|check_email)$/.test(name) ? [{ id: 'welcome', scroll: 0 }] : [{ id: 'home', scroll: 0 }];
    if (/^(camera|review|questions|analyzing)/.test(name)) { this.shot = 'A'; if (name !== 'questions') this.answers = {}; }
    if (name === 'clinics') { this.filter = 0; this.location = true; }
    if (/^result_.$/.test(name)) this.keepResult(name[7]);
    this.go(name, 'fade', { scroll: part === 'photo' ? 1750 : 0 });
  }
  keepResult(k) { this.history = [k, ...this.history.filter(x => x !== k)]; this.saved[k] = { ...this.answers }; }

  async relook() {
    const id = this.view.id, token = this.token = {};
    await this.ready(id);
    if (this.token !== token) return;
    this.freeze(); this.move = { how: 'fade', t0: performance.now() }; this.sheet = null; this.dirty = true;
    this.view.scroll = clamp(this.view.scroll, 0, this.room()); this.onLook?.();
  }
  setTheme(t) { this.theme = t; this.relook(); }
  setLang(l) { this.lang = l; this.relook(); }

  // ---------------------------------------------------------------- touching
  room() {                                              // how far the page can scroll
    const id = this.view.id;
    if (id.startsWith('pdf_')) return Math.max(0, 334 + 40 + (W - 80) * 1.4145 + 90 - H);
    return Math.max(0, this.info(id).h + this.extra() - H);
  }
  card() { const m = this.view.id.match(/^result_(.)(_h)?$/), a = m && this.saved[m[1]]; return a && Object.keys(a).length ? a : null; }
  extra() { const a = this.card(); return a ? this.patch(`answers_${a.q0 === undefined ? 0 : a.q0 + 1}`).at[3] + GAP : 0; }
  top(i) { return i.bar || (i.h > H ? STATUS : 0); }

  /** The tap areas of the screen as they are now, in canvas pixels. */
  taps() {
    if (this.view.id.startsWith('pdf_')) return [[30, 130, 300, 190, 'back']];
    const i = this.info(this.view.id), top = this.top(i), cut = this.card() ? i.answersAt : Infinity;
    return i.taps.map(([x, y, w, h, to]) => i.bar && y + h <= i.bar + 6 ? [x, y, w, h, to] : [x, y + (y >= cut ? this.extra() : 0) - this.view.scroll, w, h, to, top])
      .filter(t => t[1] + t[3] > (t[5] || 0) && t[1] < H);
  }
  overlay() {                                           // tap areas of the open dialog or sheet
    const s = this.sheet; if (!s) return null;
    if (s.kind === 'gallery') return ['A', 'B', 'none'].map((k, n) => [62 + n * 362, H - 850, 338, 338, `pick:${k}`]);
    const [x, y] = this.place(s); return this.patch(s.patch).taps.map(t => [t[0] + x - 12, t[1] + y - 12, t[2] + 24, t[3] + 24, t[4]]);
  }
  place(s) { const a = this.patch(s.patch).at; return s.kind === 'sheet' ? [0, H - a[3]] : [a[0], (H - a[3]) / 2]; }
  hit(x, y) {
    const list = this.sheet ? this.overlay() : this.taps();
    return list.find(t => x >= t[0] && x <= t[0] + t[2] && y >= Math.max(t[1], t[5] || 0) && y <= t[1] + t[3]);
  }
  tap(x, y) {
    if (this.move || !this.map) return;
    this.speed = 0; this.ripple = { x, y, t0: performance.now() }; this.dirty = true;
    const h = this.hit(x, y);
    if (h) this.act(h[4]);
    else if (this.sheet) { if (this.sheet.kind === 'gallery' ? y < H - 1070 : this.outside(x, y)) this.close(); }
    else this.hint = performance.now();
  }
  outside(x, y) { const [a, b] = this.place(this.sheet), r = this.patch(this.sheet.patch).at; return x < a || x > a + r[2] || y < b || y > b + r[3]; }
  close() { if (this.sheet && !this.sheet.off) this.sheet.off = performance.now(); }
  scrollBy(d) {
    if (this.sheet || this.move || !this.map) return false;
    const was = this.view.scroll; this.view.scroll = clamp(was + d, 0, this.room());
    if (this.view.scroll === was) return false;
    this.barAt = performance.now(); return this.dirty = true;
  }

  act(to) {
    const [verb, arg] = to.split(':'), v = this.view;
    this.dirty = true;
    switch (verb) {
      case 'back': return this.back();
      case 'close': return this.close();
      case 'theme': return this.setTheme(arg === 'toggle' ? (this.look.endsWith('dark') ? 'light' : 'dark') : arg);
      case 'lang': return this.setLang(arg);
      case 'sheet': this.sheet = { kind: 'sheet', patch: 'sheet_language', t0: performance.now() }; return;
      case 'dialog': { const [what, key] = [arg.replace(/_[AB]$/, ''), arg.slice(-1)]; this.load(`dialog_${what}`); this.sheet = { kind: 'dialog', patch: `dialog_${what}`, key, t0: performance.now() }; return; }
      case 'yes': return this.confirmed(this.sheet.patch, this.sheet.key);
      case 'switch': this[arg] = !this[arg]; return;
      case 'tick': { const i = +arg; this.ticks.has(i) ? this.ticks.delete(i) : this.ticks.add(i); return; }
      case 'agree':
        if (!this.info('consent').required.every(i => this.ticks.has(i))) { this.say('Tick the two required boxes first, as in the app.'); return; }
        this.photos = this.ticks.has(2); this.location = this.ticks.has(3); return this.go('create_account');
      case 'q0': case 'q1': case 'q2': if (this.answers[verb] === +arg) delete this.answers[verb]; else this.answers[verb] = +arg; return;
      case 'skip': this.answers = {}; return this.go('analyzing', 'push', { keep: true });
      case 'check': return this.go('analyzing', 'push', { keep: true });
      case 'gallery': for (const k of ['A', 'B', 'none']) this.load(`photo_${k}`); this.sheet = { kind: 'gallery', t0: performance.now() }; return;
      case 'pick': this.shot = arg; this.answers = {}; return this.go(`review_${arg}`);
      case 'shoot': this.shot = arg; this.answers = {}; this.flash = performance.now(); setTimeout(() => this.go(`review_${arg}_cam`), 240); return;
      case 'use': return this.go('questions');
      case 'last': return this.go(`result_${this.history[0]}_h`);
      case 'out': return this.say(TOAST[arg]);
      case 'home': return this.home();
      case 'logout': this.stack = []; return this.go('welcome', 'back');
      case 'camera': case 'camera_front':
        if (v.id.startsWith('camera')) return this.go(verb, 'fade');
        if (v.id.startsWith('review')) return this.back();
        if (/^(problem|nothing_visible)$/.test(v.id)) { this.stack = [{ id: 'home', scroll: 0 }, { id: 'start', scroll: 0 }]; return this.go(verb, 'push', { keep: true }); }
        return this.go(verb);
      default: {
        const f = to.match(/^clinics(?:_(\d))?$/);
        if (f) { this.filter = +(f[1] || 0); return this.go('clinics', v.id === 'clinics' ? 'fade' : 'push'); }
        return this.go(to);
      }
    }
  }
  confirmed(patch, key) {
    this.close();
    if (patch === 'dialog_location') { this.location = true; this.filter = 0; this.go('clinics', 'fade'); }
    if (patch === 'dialog_delete') { this.history = this.history.filter(k => k !== key); delete this.saved[key]; this.back(); }
    if (patch === 'dialog_delete_account') { this.reset(); this.stack = []; this.go('welcome', 'back'); }
  }
  say(text) { this.toast = { text, t0: performance.now() }; this.dirty = true; }

  // ---------------------------------------------------------------- drawing
  busy(now) {
    if (!this.map) return false;
    return this.dirty || this.move || this.ripple || this.flash || this.hint || this.toast || this.view.id === 'analyzing' || Math.abs(this.speed) > 1 || now - this.barAt < 1100 ||
      (this.sheet && (this.sheet.off || now - this.sheet.t0 < 400));
  }
  put(name, x, y) { const r = this.got(name); if (r) this.g.drawImage(r.im, x, y); }

  page(now) {
    const g = this.g, v = this.view, id = v.id;
    if (id.startsWith('pdf_')) return this.pdf(id[4]);
    const i = this.info(id), r = this.got(this.pic(id));
    if (!r) return false;
    const top = this.top(i), s = v.scroll, a = this.card();
    g.fillStyle = r.end; g.fillRect(0, 0, W, H);
    g.save(); g.beginPath(); g.rect(0, top, W, H - top); g.clip();
    const draw = (from, to, at) => { const y0 = Math.max(from, from + top - at), y1 = Math.min(to, from + H - at); if (y1 > y0) g.drawImage(r.im, 0, y0, W, y1 - y0, 0, at + y0 - from, W, y1 - y0); };
    if (a) {
      const y = i.answersAt; draw(0, y, -s); this.answersCard(a, y - s); draw(y, r.im.height, y + this.extra() - s);
    } else draw(0, r.im.height, -s);
    g.translate(0, -s); this.state(id, i, now); g.restore();
    if (top) { g.drawImage(r.im, 0, 0, W, top, 0, 0, W, top); if (s > 2) { g.fillStyle = r.light ? 'rgba(28,27,58,.10)' : 'rgba(201,198,255,.13)'; g.fillRect(0, top - 2, W, 2); } }
    if (id === 'analyzing') this.progress(i, now, r);
    return r.light;
  }
  state(id, i, now) {
    const at = n => { const p = this.patch(n); if (p) this.put(n, p.at[0], p.at[1]); };
    if (id === 'consent') { for (const t of this.ticks) at(`consent_tick${t}`); if (i.required.every(t => this.ticks.has(t))) at('consent_go'); }
    if (id === 'questions') for (const [q, n] of Object.entries(this.answers)) at(`${q}_${n}`);
    if (id === 'settings') {
      if (this.theme === 'auto') at('theme_auto'); if (this.lang === 'auto') at('lang_auto');
      if (!this.photos) at('switch_photos'); if (!this.location) at('switch_location');
    }
  }
  answersCard(a, y) {
    const n = `answers_${a.q0 === undefined ? 0 : a.q0 + 1}`, x = this.patch(n).at[0]; this.put(n, x, y);
    for (const q of ['q1', 'q2']) {
      const p = a[q] !== undefined ? `answer_${q}_${a[q]}` : q === 'q1' && a.q0 === undefined ? 'answer_q1_none' : null;
      if (p) this.put(p, x + this.patch(p).at[0], y + this.patch(p).at[1]);
    }
  }
  /** Where the star glows on this screen, or null. phone3d.js draws the glow, so a still screen costs nothing. */
  star() {
    if (!this.map || this.move || this.sheet || calm) return null;
    const s = this.info(this.view.id)?.star; if (!s) return null;
    const y = s[1] + s[3] / 2 - this.view.scroll; return y < STATUS + s[3] / 2 ? null : [s[0] + s[2] / 2, y, s[2] * 1.9, this.look.endsWith('light')];
  }
  progress(i, now, r) {
    const g = this.g, p = clamp((now - this.since) / ANALYSIS, 0, 1), [x, y, w] = i.ring, R = w / 2 - 6, cx = x + w / 2, cy = y + w / 2, [track, ink] = r.light ? ['#DDDAF0', '#4C46D1'] : ['#26284F', '#B9B5FF'];
    const arc = (width, color, end) => { g.lineWidth = width; g.strokeStyle = color; g.beginPath(); g.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + end * 2 * Math.PI); g.stroke(); };
    const px = this.behind(r, 40, y + w / 2);
    g.lineCap = 'butt'; arc(30, px, 1); arc(12, track, 1); g.lineCap = 'round'; if (p > .004) arc(12, ink, p);
    const [lx, ly, lw, lh] = i.line; g.fillStyle = track; g.beginPath(); g.roundRect(lx, ly, lw, lh, lh / 2); g.fill(); g.fillStyle = ink; g.beginPath(); g.roundRect(lx, ly, Math.max(lh, lw * p), lh, lh / 2); g.fill();
  }
  behind(r, x, y) {                                      // the page color beside the ring
    if (r.mid) return r.mid;
    const s = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); s.canvas.width = s.canvas.height = 1; s.drawImage(r.im, x, y, 1, 1, 0, 0, 1, 1);
    const d = s.getImageData(0, 0, 1, 1).data; return r.mid = `rgb(${d[0]},${d[1]},${d[2]})`;
  }
  pdf(k) {                                               // the app's real PDF, in the phone's own viewer
    const g = this.g, r = this.got(`report_${k}`), w = W - 80, h = w * 1.4145, y = 334 + 40 - this.view.scroll;
    g.fillStyle = '#D5D5DE'; g.fillRect(0, 0, W, H);
    if (r) {
      g.save(); g.shadowColor = 'rgba(0,0,0,.25)'; g.shadowBlur = 40; g.fillStyle = '#fff'; g.fillRect(40, y, w, h); g.restore(); g.drawImage(r.im, 40, y, w, h);
      const a = this.saved[k] || {}, f = w / 2000;
      PDF_ANSWERS.forEach(([row, words], n) => {
        const v = a[`q${n}`]; if (v === undefined) return;
        g.fillStyle = '#fff'; g.fillRect(40 + 545 * f, y + (row - 24) * f, 300 * f, 46 * f);
        g.fillStyle = '#1C1B3A'; g.font = `400 ${32 * f}px Inter, sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(words[v], 40 + 551 * f, y + row * f);
      });
    }
    g.fillStyle = '#F7F7FA'; g.fillRect(0, 0, W, 334); g.fillStyle = 'rgba(28,27,58,.14)'; g.fillRect(0, 332, W, 2);
    g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#4C46D1'; g.font = '500 46px Inter, sans-serif'; g.fillText('Close', 60, 234);
    g.textAlign = 'center'; g.fillStyle = '#1C1B3A'; g.font = '600 42px Inter, sans-serif'; g.fillText(`lumis-screening-${k === 'A' ? 1 : 2}.pdf`, W / 2 + 40, 234);
    return true;
  }

  over(now) {                                            // dialog, sheet or photo picker
    const s = this.sheet, g = this.g; if (!s) return;
    const t = calm ? 1 : clamp((now - s.t0) / 260, 0, 1), o = s.off ? (calm ? 1 : clamp((now - s.off) / 200, 0, 1)) : 0, e = ease(t) * (1 - ease(o));
    if (s.off && o >= 1) { this.sheet = null; this.dirty = true; return; }
    g.fillStyle = `rgba(0,0,0,${.55 * e})`; g.fillRect(0, 0, W, H); g.save();
    if (s.kind === 'gallery') {
      const h = 1070; g.translate(0, h * (1 - e)); const y = H - h;
      g.fillStyle = '#1B1C2E'; g.beginPath(); g.roundRect(0, y, W, h + 60, [64, 64, 0, 0]); g.fill();
      g.fillStyle = '#4E5072'; g.beginPath(); g.roundRect(W / 2 - 55, y + 28, 110, 12, 6); g.fill();
      g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#F3EFE6'; g.font = '600 50px Inter, sans-serif'; g.fillText('Photos', 62, y + 130);
      ['A', 'B', 'none'].forEach((k, n) => {
        const x = 62 + n * 362, py = H - 850, r = this.got(`photo_${k}`);
        g.save(); g.beginPath(); g.roundRect(x, py, 338, 338, 24); g.clip(); g.fillStyle = '#2A2C48'; g.fillRect(x, py, 338, 338);
        if (r) { const q = Math.min(r.im.width, r.im.height); g.drawImage(r.im, (r.im.width - q) / 2, (r.im.height - q) / 2, q, q, x, py, 338, 338); } else this.dirty = true;
        g.restore(); g.fillStyle = '#F3EFE6'; g.font = '500 40px Inter, sans-serif'; g.fillText(['Photo A', 'Photo B', 'Not skin'][n], x, py + 388);
        g.fillStyle = '#A9A9C6'; g.font = '400 33px Inter, sans-serif'; g.fillText(['A clear case', 'A hard case', 'A night sky'][n], x, py + 438);
      });
      g.fillStyle = '#A9A9C6'; g.font = '400 35px Inter, sans-serif';
      ['A and B are the two sample photos from the user study.', 'Each opens the result the real Lumis model gave it.', 'Source: SCIN dataset (Google Health, Stanford Medicine).'].forEach((l, n) => g.fillText(l, 62, H - 270 + n * 54));
    } else {
      const r = this.got(s.patch), a = this.patch(s.patch).at, [x, y] = this.place(s);
      if (s.kind === 'sheet') { g.translate(0, a[3] * (1 - e)); g.beginPath(); g.roundRect(x, y, a[2], a[3], [84, 84, 0, 0]); }
      else { g.globalAlpha = e; g.translate(W / 2, H / 2); g.scale(.92 + .08 * e, .92 + .08 * e); g.translate(-W / 2, -H / 2); g.beginPath(); g.roundRect(x, y, a[2], a[3], 36); }
      g.clip(); if (r) g.drawImage(r.im, x, y);
    }
    g.restore();
  }

  bars(light) {                                          // status bar, camera island, home indicator
    const g = this.g, ink = light ? '#1C1B3A' : '#F3EFE6';
    g.fillStyle = ink; g.strokeStyle = ink; g.font = '600 44px Inter, sans-serif'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText('9:41', 118, 68);
    g.save(); g.globalAlpha = .5; g.lineWidth = 4; g.beginPath(); g.roundRect(984, 48, 78, 38, 11); g.stroke(); g.restore();
    g.beginPath(); g.roundRect(991, 55, 54, 24, 5); g.fill(); g.fillRect(1066, 60, 5, 14);
    for (let i = 0; i < 4; i++) { g.beginPath(); g.roundRect(908 + i * 15, 82 - (12 + i * 8), 10, 12 + i * 8, 3); g.fill(); }
    g.fillStyle = '#000'; g.beginPath(); g.roundRect(W / 2 - 150, 26, 300, 82, 41); g.fill();
    const c = g.createRadialGradient(W / 2 + 106, 65, 1, W / 2 + 108, 67, 17); c.addColorStop(0, '#34387A'); c.addColorStop(.5, '#14152E'); c.addColorStop(1, '#070812'); g.fillStyle = c; g.beginPath(); g.arc(W / 2 + 108, 67, 17, 0, 7); g.fill();
    g.save(); g.globalAlpha = .65; g.fillStyle = ink; g.beginPath(); g.roundRect(W / 2 - 190, H - 26, 380, 11, 6); g.fill(); g.restore();
  }

  draw(now) {
    const g = this.g, dt = Math.min(60, now - this.lastDraw);
    this.lastDraw = now; this.dirty = false;
    if (Math.abs(this.speed) > 1) { if (!this.scrollBy(this.speed * dt / 16)) this.speed = 0; this.speed *= Math.pow(.95, dt / 16); }
    let light;
    if (this.move) {
      const m = this.move, t = calm ? 1 : clamp((now - m.t0) / (m.how === 'fade' ? 260 : 360), 0, 1), e = ease(t), d = m.how === 'back' ? -1 : 1;
      if (m.how === 'fade') { light = this.page(now); this.bars(light); g.globalAlpha = 1 - e; g.drawImage(this.snap, 0, 0); g.globalAlpha = 1; }
      else {
        g.save(); g.translate(d * W * (1 - e), 0); light = this.page(now); g.restore();
        const x = -d * W * .3 * e, edge = d * W * (1 - e);
        g.save(); g.beginPath(); if (d > 0) g.rect(0, 0, edge, H); else g.rect(W + edge, 0, -edge, H); g.clip(); g.drawImage(this.snap, x, 0); g.fillStyle = `rgba(5,6,16,${.5 * e})`; g.fillRect(0, 0, W, H); g.restore();
        this.bars(light);
      }
      if (t >= 1) { this.move = null; this.dirty = true; }
    } else {
      light = this.page(now); this.over(now); this.bars(light && !this.sheet);
      const room = this.room(), q = now - this.barAt;
      if (room && q < 1100) { const h = Math.max(140, (H - 420) * H / (H + room)); g.fillStyle = light ? 'rgba(28,27,58,.38)' : 'rgba(243,239,230,.42)'; g.globalAlpha = clamp((1100 - q) / 300, 0, 1); g.beginPath(); g.roundRect(W - 18, 340 + (H - 420 - h) * this.view.scroll / room, 9, h, 5); g.fill(); g.globalAlpha = 1; }
    }
    if (this.hint) {                                      // tapped beside a button: show what can be tapped
      const t = (now - this.hint) / 900;
      if (t >= 1) { this.hint = 0; this.dirty = true; } else { g.strokeStyle = light ? `rgba(76,70,209,${.8 * Math.sin(Math.PI * t)})` : `rgba(214,211,255,${.9 * Math.sin(Math.PI * t)})`; g.lineWidth = 7; for (const h of this.taps()) { g.beginPath(); g.roundRect(h[0], h[1], h[2], h[3], 28); g.stroke(); } }
    }
    if (this.ripple) {
      const t = (now - this.ripple.t0) / 420;
      if (t >= 1) { this.ripple = null; this.dirty = true; } else { g.fillStyle = light ? `rgba(76,70,209,${.22 * (1 - t)})` : `rgba(214,211,255,${.36 * (1 - t)})`; g.beginPath(); g.arc(this.ripple.x, this.ripple.y, 40 + 120 * ease(t), 0, 7); g.fill(); }
    }
    if (this.toast) {
      const t = now - this.toast.t0;
      if (t > 2800) { this.toast = null; this.dirty = true; } else {
        g.save(); g.globalAlpha = Math.min(1, t / 180, (2800 - t) / 300); g.font = '500 40px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
        const lines = [''], max = W - 260; for (const w of this.toast.text.split(' ')) { const l = lines.at(-1); if (g.measureText(`${l} ${w}`).width > max) lines.push(w); else lines[lines.length - 1] = l ? `${l} ${w}` : w; }
        const h = 70 + lines.length * 54, y = H - 150 - h; g.fillStyle = '#2B2A5E'; g.beginPath(); g.roundRect(80, y, W - 160, h, 40); g.fill(); g.fillStyle = '#F3EFE6'; lines.forEach((l, n) => g.fillText(l, W / 2, y + 62 + n * 54)); g.restore();
      }
    }
    if (this.flash) { const t = (now - this.flash) / 300; if (t >= 1) { this.flash = 0; this.dirty = true; } else { g.fillStyle = `rgba(255,255,255,${.9 * (1 - t)})`; g.fillRect(0, 0, W, H); } }
    if (this.view.id === 'analyzing' && !this.move && now - this.since > ANALYSIS && !this.leaving) {
      this.leaving = true; if (this.shot !== 'none') this.keepResult(this.shot);
      this.stack = [{ id: 'home', scroll: 0 }];
      this.go(this.shot === 'none' ? 'problem' : `result_${this.shot}`, 'push', { keep: true }).then(() => { this.leaving = false; });
    }
  }
}
