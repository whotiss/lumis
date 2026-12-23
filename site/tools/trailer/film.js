// The trailer's stage: the website's own 3D phone, moved by shots.js, one exact moment at a time.
import * as THREE from 'three';
import { LumisPhone } from '../../js/phone3d.js';
import { W, H } from '../../js/phone-app.js';
import { ACTS, END, FPS, SCAN, SCROLLS, SHOTS, STATS, STATS_TO, WORDS } from './shots.js';

const OW = 1920, OH = 1080, clock = window.__clock;
const lerp = (a, b, t) => a + (b - a) * t, sat = x => Math.max(0, Math.min(1, x)), smooth = x => { x = sat(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const out = x => 1 - Math.pow(1 - sat(x), 4), inn = x => Math.pow(sat(x), 3);
const mixed = (a, b, t) => Array.isArray(a) ? a.map((v, i) => lerp(v, b[i], t)) : lerp(a, b, t);

LumisPhone.prototype.frame = () => {};                  // the website's own animation stays off
const P = new LumisPhone(document.getElementById('host'), { base: '../../' }), app = P.screen;
P.pace = () => {};

function poseAt(t) {
  const one = i => { const s = SHOTS[i], to = SHOTS[i + 1]?.at ?? END, u = (t - s.at) / (to - s.at), p = { star: s.star, bg: s.bg };
    for (const k in s.a) p[k] = lerp(s.a[k], s.b[k], u); return p; };
  let p = one(0);
  for (let i = 1; i < SHOTS.length; i++) {
    const s = SHOTS[i], u = smooth((t - (s.at - s.tr * .5)) / s.tr);
    if (u > 0) { const q = one(i); if (u >= 1) p = q; else for (const k in q) p[k] = mixed(p[k], q[k], u); }
  }
  return p;
}
const OPEN = { Screen: 10.4, FrontGlass: 9.7, Chip: 6.6, Board: 2.8, Battery: 2.8, Frame: -1.2, BackGlass: -5.2, BackStar: -5.2, CameraModule: -7.3 };
let now3 = null;
function stage(t) {
  const p = now3 = poseAt(t), g = P.phone;
  g.scale.setScalar(p.s); g.position.set(p.x * P.vw, p.y * P.vh + Math.sin(t * 1.4) * .08, 0);
  g.rotation.set(p.pitch, p.yaw, p.roll, 'YXZ');
  for (const [n, q] of Object.entries(P.parts)) q.o.position.z = q.z + (OPEN[n] || 0) * p.open;
  const c = P.parts.Chip, turn = Math.PI * Math.min(1, p.open); c.o.rotation.y = turn; c.o.position.x = (c.x ??= c.o.position.x) + 1.5 * p.open;
  P.parts.Board.o.rotation.y = P.parts.Battery.o.rotation.y = turn; P.fill.intensity = 1.1 * p.open;
  P.scene.environmentIntensity = p.env; P.scene.environmentRotation.y = p.turn;
  const s = P.starGroup, k = p.star[2]; s.visible = k > .02;
  if (s.visible) { s.position.set(p.star[0] * P.vw, p.star[1] * P.vh, 1); s.scale.setScalar(k); P.star.rotation.set(Math.sin(t * 1.1) * .16, Math.sin(t * .9) * .55, 0); P.halo.material.opacity = .6 + .16 * Math.sin(t * 3); }
  P.dust.position.set(-p.x * 5 - t * .12, -p.y * 2, t * .5); P.dust.material.opacity = .6 * (1 - p.bg[2]);
  const w = app.star(); P.pulse.visible = !!w;
  if (w) {
    const f = P.face, u = (f.max.x - f.min.x) / W, m = P.pulse.material;
    P.pulse.position.set(f.min.x + w[0] * u, f.max.y - w[1] * u, f.max.z + .02); P.pulse.scale.setScalar(w[2] * u);
    m.blending = w[3] ? THREE.NormalBlending : THREE.AdditiveBlending; m.color.set(w[3] ? '#6E68F0' : '#ffffff'); m.opacity = (w[3] ? .16 : .34) * (.7 + .3 * Math.sin(t * 5));
  }
  P.r.render(P.scene, P.cam);
}

// ---------------------------------------------------------------- words
const tc = Object.assign(document.createElement('canvas'), { width: OW, height: OH }), g = tc.getContext('2d');
function line(text, x, y, font, size, ink, t, from, to, snap) {
  g.font = font; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = ink;
  const words = text.split(' '), gap = g.measureText(' ').width, leave = snap ? sat((t - to) / .06) : inn((t - to) / .2);
  words.forEach((w, i) => {
    const k = out((t - from - i * Math.min(.055, .3 / words.length)) / (snap ? .26 : .5)), wide = g.measureText(w).width;
    if (k > 0 && leave < 1) { g.save(); g.beginPath(); g.rect(x - 20, y - size * 1.02, wide + 40, size * 1.36); g.clip(); g.globalAlpha = sat(k * 1.6) * (1 - leave); g.fillText(w, x, y + size * (1.05 * (1 - k)) - size * .35 * leave); g.restore(); }
    x += wide + gap;
  });
}
function words(t, T) {
  g.clearRect(0, 0, OW, OH);
  for (const b of WORDS) {
    if (t < b.from || t > b.to + .22) continue;
    const size = b.size || 0, lead = size * 1.04, n = b.title.length, y0 = b.y - (n - 1) * lead / 2 + size * .33;
    b.title.forEach((s, i) => line(s, b.x, y0 + i * lead, `300 ${size}px Jost, "Microsoft YaHei UI Light", "Microsoft YaHei UI", sans-serif`, size, b.ink || '#F3EFE6', t, b.from + i * .09, b.to, b.snap));
    const ss = b.subSize || 38, ys = n ? y0 + (n - 1) * lead + (b.gap ? b.gap * .62 : 88) : b.y;
    (b.sub || []).forEach((s, i) => line(s, b.x + (n ? 6 : 0), ys + i * ss * 1.38, `400 ${ss}px Inter, sans-serif`, ss, b.subInk || '#C9C6FF', t, b.from + .22 + i * .08, b.to));
  }
  for (const s of STATS) {
    if (t < s.from || t > STATS_TO + .22) continue;
    const k = out((Math.floor(T * 30) / 30 - s.from) / .85), v = (s.value * k).toFixed(s.digits), x = 150, a = sat((t - s.from) / .2) * (1 - inn((t - STATS_TO) / .2)), up = 26 * (1 - out((t - s.from) / .5));
    g.save(); g.globalAlpha = a; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = '#F3EFE6'; g.font = '300 150px Jost'; g.fillText(v, x, s.y + 40 + up);
    const wv = g.measureText(v).width; g.font = '300 74px Jost'; g.fillStyle = '#A9A6FF'; g.fillText(s.unit, x + wv + 6, s.y + 40 + up); g.restore();
    line(s.label, x + 6, s.y + 100, '400 33px Inter, sans-serif', 33, '#C9C6FF', t, s.from + .15, STATS_TO);
  }
}

// ---------------------------------------------------------------- film: every short exposure is added up in linear light
const R = new THREE.WebGLRenderer({ preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setPixelRatio(1); R.setSize(OW, OH, false); R.domElement.id = 'out'; document.body.append(R.domElement);
R.autoClear = false; R.outputColorSpace = THREE.LinearSRGBColorSpace;
const rt = (w, h, type = THREE.HalfFloatType) => new THREE.WebGLRenderTarget(w, h, { type, depthBuffer: false });
const accS = rt(OW, OH, THREE.FloatType), accT = rt(OW, OH, THREE.FloatType), b1 = rt(480, 270), b2 = rt(480, 270), b3 = rt(160, 90), b4 = rt(160, 90);
const canvasTex = c => Object.assign(new THREE.CanvasTexture(c), { premultiplyAlpha: true, generateMipmaps: false, minFilter: THREE.LinearFilter, colorSpace: THREE.NoColorSpace });
const tP = canvasTex(P.r.domElement), tT = canvasTex(tc);
const pic = async n => { const im = new Image(); im.src = `../../assets/img/${n}.webp`; await im.decode(); const x = new THREE.Texture(im); x.needsUpdate = true; x.colorSpace = THREE.NoColorSpace; x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; return x; };
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const LIN = 'vec3 lin(vec3 c){c=clamp(c,0.,1.);return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}vec3 srgb(vec3 c){c=max(c,0.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}';
const mat = (fs, u, add) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: LIN + fs, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false, transparent: !!add, ...(add ? { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor } : { blending: THREE.NoBlending }) });
const U = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
const mScene = mat(`uniform sampler2D p,n,d,y;uniform vec4 bg;uniform vec3 at;uniform float k,flash;varying vec2 v;
  void main(){vec2 u=(v-.5)*.90+.5;vec2 o=vec2(at.x*.05,at.y*.03);
   vec3 c=vec3(0.);float s=bg.x+bg.y+bg.z;c+=bg.x*texture2D(n,u+o).rgb;c+=bg.y*texture2D(d,vec2(u.x,u.y)+o).rgb;c+=bg.z*texture2D(y,u+o).rgb;c=c/max(s,1.)*bg.w;
   vec2 q=(v-vec2(.5+at.x,.5+at.y*.4))*vec2(1.78,1.);float r=exp(-dot(q,q)*5.5);c+=vec3(.36,.34,.86)*r*.30*at.z*(1.-bg.z);
   vec4 f=texture2D(p,v);c=f.rgb+c*(1.-f.a);c+=flash*vec3(.93,.92,1.);gl_FragColor=vec4(lin(c)*k,1.);}`, U({ p: tP, n: null, d: null, y: null, bg: new THREE.Vector4(), at: new THREE.Vector3(), k: 1, flash: 0 }), true);
const mText = mat('uniform sampler2D x;uniform float k;varying vec2 v;void main(){vec4 c=texture2D(x,v);gl_FragColor=vec4(c.a>0.?lin(c.rgb/c.a)*c.a:vec3(0.),c.a)*k;}', U({ x: tT, k: 1 }), true);
const mBright = mat('uniform sampler2D x;varying vec2 v;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++)c+=texture2D(x,v+(vec2(float(i),float(j))-1.5)/vec2(1920.,1080.)).rgb/16.;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.42,1.,l),1.);}', U({ x: null }));
const mBlur = mat('uniform sampler2D x;uniform vec2 s;varying vec2 v;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-9;i<=9;i++){float f=float(i),g=exp(-f*f/32.);c+=texture2D(x,v+s*f).rgb*g;w+=g;}gl_FragColor=vec4(c/w,1.);}', U({ x: null, s: new THREE.Vector2() }));
const mFin = mat(`uniform sampler2D s,t,a,b;uniform float seed,fade,bloom,vig;varying vec2 v;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  void main(){vec3 c=texture2D(s,v).rgb;c+=(texture2D(a,v).rgb*.16+texture2D(b,v).rgb*.48)*bloom*(1.-.6*clamp(c,0.,1.));vec2 q=v-.5;c*=1.-vig*smoothstep(.12,.8,dot(q,q)*2.);
   vec3 k=c;c=mix(k,.8+.2*(1.-exp(-(k-.8)/.2)),step(.8,k));vec4 x=texture2D(t,v);c=c*(1.-x.a)+x.rgb;c=srgb(c*fade);vec2 g=gl_FragCoord.xy;c+=(h(g+seed*17.)+h(g+seed*31.+71.)-1.)*1.3/255.;gl_FragColor=vec4(c,1.);}`, U({ s: accS.texture, t: accT.texture, a: b1.texture, b: b3.texture, seed: 0, fade: 1, bloom: .5, vig: .35 }));
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); qm.frustumCulled = false; qs.add(qm);
const pass = (m, target, clear) => { qm.material = m; R.setRenderTarget(target); if (clear) { R.setClearColor(0, 0); R.clear(); } R.render(qs, qc); };

// ---------------------------------------------------------------- time
let acts, at = -1, fired = 0;
async function until(t) {                                // everything a finger has done up to t
  while (fired < acts.length && acts[fired][0] <= t + 1e-6) { const [w, f] = acts[fired++]; clock.t = 1e6 + w * 1000; app.draw(clock.t); await f(); }
  clock.t = 1e6 + t * 1000;
}
const flashAt = t => (t > 5 && t < 5.35 ? .34 * Math.pow(1 - (t - 5) / .35, 2) : 0) + (t > 8.5 && t < 9 ? .16 * Math.pow(1 - (t - 8.5) / .5, 2) : 0) + (t > 2 && t < 2.5 ? .10 * Math.pow(1 - (t - 2) / .5, 2) : 0);
async function shoot(f, N = 10, shutter = .5) {
  const T = f / FPS; await until(T);
  if (app.view.id === 'analyzing') { app.leaving = true; app.since = clock.t - 4100 * lerp(.02, .995, sat((T - SCAN[0]) / (SCAN[1] - SCAN[0]))); }
  for (const [a, b, px] of SCROLLS) if (T >= a && T <= b + .1 && !app.move) { app.view.scroll = Math.min(px, app.room()) * smooth((T - a) / (b - a)); app.dirty = true; }
  app.draw(clock.t); P.tex.needsUpdate = true;
  const v0 = poseAt(T - .5 / FPS), v1 = poseAt(T + .5 / FPS), speed = Math.abs(v1.yaw - v0.yaw) * 3 + Math.abs(v1.x - v0.x) * 14 + Math.abs(v1.s - v0.s) * 3;
  if (N > 2 && speed > .25) N = Math.min(28, Math.round(N * (1 + speed * 2.2)));
  for (let i = 0; i < N; i++) {
    const t = Math.max(0, T + ((i + .5) / N - .5) * shutter / FPS);
    // a shift of less than a pixel per exposure: smooth edges
    P.cam.setViewOffset(OW, OH, ((i * .618) % 1) - .5, ((i * .382 + .2) % 1) - .5, OW, OH);
    stage(t); words(t, T); tP.needsUpdate = tT.needsUpdate = true;
    const p = now3, u = mScene.uniforms; u.bg.value.set(...p.bg); u.at.value.set(p.x, p.y, sat(p.env)); u.k.value = 1 / N; u.flash.value = flashAt(t); mText.uniforms.k.value = 1 / N;
    pass(mScene, accS, !i); pass(mText, accT, !i);
  }
  mBright.uniforms.x.value = accS.texture; pass(mBright, b1, true);
  const blur = (a, b, w, h, k) => { mBlur.uniforms.x.value = a.texture; mBlur.uniforms.s.value.set(k / w, 0); pass(mBlur, b, true); mBlur.uniforms.x.value = b.texture; mBlur.uniforms.s.value.set(0, k / h); pass(mBlur, a, true); };
  blur(b1, b2, 480, 270, 1); mBlur.uniforms.x.value = b1.texture; mBlur.uniforms.s.value.set(1 / 480, 0); pass(mBlur, b3, true); blur(b3, b4, 160, 90, 1.2);
  const F = mFin.uniforms; F.seed.value = f % 997; F.fade.value = smooth(T / .35) * (1 - smooth((T - (END - .45)) / .4)); F.bloom.value = .55 * (1 - now3.bg[2] * .85); F.vig.value = .38 * (1 - now3.bg[2] * .8);
  pass(mFin, null, true); at = f; return N;
}
window.film = {
  FPS, END, shoot,
  /** Sends one finished frame, as plain pixels, to the program that writes the video. */
  async send(f, url, N) {
    const n = await shoot(f, N), gl = R.getContext(), px = film.px ||= new Uint8Array(OW * OH * 4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, OW, OH, gl.RGBA, gl.UNSIGNED_BYTE, px); if (gl.getError()) return 'GL error';
    const r = await fetch(url, { method: 'POST', body: px }); return r.ok ? n : 'not sent';
  },
  async sheet(times, cols, w, N = 6) {
    const h = Math.round(w * OH / OW), c = document.createElement('canvas'); c.width = w * cols; c.height = h * Math.ceil(times.length / cols); const k = c.getContext('2d'); k.imageSmoothingQuality = 'high';
    for (let i = 0; i < times.length; i++) { await shoot(Math.round(times[i] * FPS), N); k.drawImage(R.domElement, i % cols * w, Math.floor(i / cols) * h, w, h); k.font = '600 15px sans-serif'; k.fillStyle = '#fff'; k.strokeStyle = '#000'; k.lineWidth = 3; const s = times[i].toFixed(2); k.strokeText(s, i % cols * w + 8, Math.floor(i / cols) * h + 20); k.fillText(s, i % cols * w + 8, Math.floor(i / cols) * h + 20); }
    return c.toDataURL('image/jpeg', .9).split(',')[1];
  },
};
(async () => {
  const [n, d, y] = await Promise.all([pic('night'), pic('dunes'), pic('day')]); Object.assign(mScene.uniforms, { n: { value: n }, d: { value: d }, y: { value: y } });
  await P.ready; P.r.setAnimationLoop(null); P.r.setPixelRatio(1.5); P.r.setSize(OW, OH, false); P.cam.aspect = OW / OH; P.cam.updateProjectionMatrix(); P.vh = 2 * 45 * Math.tan(THREE.MathUtils.degToRad(13)); P.vw = P.vh * OW / OH; P.resize = () => {};
  await Promise.all(['300 100px Jost', '400 100px Jost', '400 30px Inter', '500 30px Inter', '600 30px Inter'].map(f => document.fonts.load(f)));
  clock.t = 1e6; clock.held = true; acts = ACTS(app);
  const all = [['dark', 'en', ['welcome', 'camera', 'review_A_cam', 'questions', 'analyzing', 'result_A', 'clinics', 'home', 'home_A']], ...['en', 'ms', 'zh'].map(l => ['light', l, ['home', 'home_A']])];
  for (const [th, l, ids] of all) { app.theme = th; app.lang = l; for (const id of ids) { await app.load(id === 'analyzing' ? 'analyzing_1' : id); if (id === 'analyzing') await app.load('analyzing_2'); if (id === 'questions' || id === 'result_A') await Promise.all(app.needs(id).map(x => app.load(x))); } }
  app.theme = 'dark'; app.lang = 'en'; app.view = { id: 'welcome', scroll: 0 }; app.draw(clock.t);
  window.filmReady = true;
})().catch(e => { window.filmError = String(e.stack || e); });
