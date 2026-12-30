// The working 3D phone. The model comes from site/tools/build_phone.py (Blender); its screen is a canvas that runs the
// Lumis app (phone-app.js). Tap the screen to use it, then scroll inside it; drag to turn the phone.
// Plain paths, here and inside vendor/three: an import map needs Safari 16.4, and older iPads and iPhones lost the phone.
import * as THREE from '../vendor/three/three.module.js';
import { GLTFLoader } from '../vendor/three/loaders/GLTFLoader.js';
import { H, PhoneApp, W } from './phone-app.js';

const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const lerp = (a, b, t) => a + (b - a) * t;

// How the phone stands in each part of the story. Angles in radians; x and y as a share of the visible area.
const TURN = Math.PI * 2;
const POSES = {
  hero: { yaw: -.46, pitch: .10, roll: .035, x: .23, y: 0, s: 1, open: 0, star: [-.13, .33, 1.5] },
  say: { yaw: .34, pitch: .04, roll: 0, x: .22, y: 0, s: 1.03, open: 0, star: [.15, .34, .9] },
  photo: { yaw: TURN - .30, pitch: .05, roll: -.02, x: .22, y: 0, s: 1.05, open: 0, star: [-.14, .26, 1.1] },
  questions: { yaw: TURN + .26, pitch: .03, roll: 0, x: .22, y: 0, s: 1.03, open: 0, star: [.16, .10, .8] },
  analyzing: { yaw: TURN, pitch: 0, roll: 0, x: .22, y: 0, s: 1.1, open: 0, star: [-.15, -.28, 1.3] },
  result: { yaw: TURN - .24, pitch: .03, roll: 0, x: .22, y: 0, s: 1.1, open: 0, star: [.16, .36, 1.7] },
  clinics: { yaw: TURN + .30, pitch: .05, roll: .02, x: .22, y: 0, s: 1.05, open: 0, star: [-.15, .30, 1] },
  apart: { yaw: TURN - .98, pitch: .20, roll: 0, x: .235, y: -.01, s: .74, open: 1, star: [.24, .38, .8] },
};
// The look of each part, by the name of its material in Blender.
const P = o => new THREE.MeshPhysicalMaterial(o);
const FINISH = {
  Titanium: () => P({ color: '#A3A0B4', metalness: 1, roughness: .3, clearcoat: .2, clearcoatRoughness: .4 }),
  'Back glass': () => P({ color: '#5B5885', metalness: .25, roughness: .46, clearcoat: .35, clearcoatRoughness: .35, side: THREE.DoubleSide }),
  'Camera glass': () => P({ color: '#4A4775', metalness: .2, roughness: .14, clearcoat: 1, clearcoatRoughness: .05 }),
  'Black glass': () => P({ color: '#04050B', metalness: 0, roughness: .05, clearcoat: 1, clearcoatRoughness: .02 }),
  Lens: () => P({ color: '#0A0D24', metalness: 0, roughness: .02, clearcoat: 1, clearcoatRoughness: 0, iridescence: 1, iridescenceIOR: 1.9, iridescenceThicknessRange: [260, 420], transparent: true, opacity: .34, depthWrite: false }),
  'Lens core': () => P({ color: '#1A1850', metalness: .2, roughness: .06, clearcoat: 1, iridescence: 1, iridescenceIOR: 2.1, iridescenceThicknessRange: [180, 520] }),
  'Lens ring': () => P({ color: '#A9A5DC', metalness: 1, roughness: .16 }),
  Mark: () => P({ color: '#D9D6FF', metalness: .55, roughness: .3, emissive: '#8F8AE8', emissiveIntensity: .35 }),
  Board: () => P({ color: '#26295F', metalness: .1, roughness: .5, clearcoat: .4 }),
  Battery: () => P({ color: '#3A3C5C', metalness: .5, roughness: .42 }),
  Shield: () => P({ color: '#8886B0', metalness: 1, roughness: .34 }),
  Contacts: () => P({ color: '#D9C9A0', metalness: 1, roughness: .25 }),
  Chip: () => P({ color: '#4C46D1', metalness: .5, roughness: .25, clearcoat: .8, clearcoatRoughness: .1 }),
};
const OPEN = { Screen: 10.4, FrontGlass: 9.7, Chip: 6.6, Board: 2.8, Battery: 2.8, Frame: -1.2, BackGlass: -5.2, BackStar: -5.2, CameraModule: -7.3 };

export class LumisPhone {
  constructor(host, { base = '', onScreen = () => {}, labels = [] } = {}) {
    this.host = host; this.labels = labels; this.pose = 'hero'; this.v = { ...POSES.hero, star: [...POSES.hero.star] };
    this.spin = { yaw: 0, pitch: 0 }; this.look = { x: 0, y: 0 }; this.visible = true;
    const r = this.r = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    this.ratio = Math.min(2.5, Math.max(2, devicePixelRatio)); r.setPixelRatio(this.ratio);     // drawn at twice the size or more, then scaled down: clean edges
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.05;
    host.appendChild(r.domElement);
    this.scene = new THREE.Scene();
    this.scene.environment = this.studio(r);
    this.halo = this.glow();
    this.scene.environmentIntensity = 1.12;               // only soft light: a lamp would mirror itself across the whole flat screen
    this.fill = new THREE.HemisphereLight('#dcd9ff', '#8f8bd0', 0); this.scene.add(this.fill);
    this.cam = new THREE.PerspectiveCamera(26, 1, 1, 200); this.cam.position.set(0, 0, 45);
    this.screen = new PhoneApp(base, onScreen);
    this.tex = new THREE.CanvasTexture(this.screen.canvas);
    Object.assign(this.tex, { flipY: false, colorSpace: THREE.SRGBColorSpace, anisotropy: r.capabilities.getMaxAnisotropy() });
    this.stars();
    this.ready = this.build(base);
    this.events();
    new ResizeObserver(() => this.resize()).observe(host);
    new IntersectionObserver(e => { this.visible = e[0].isIntersecting; }, { rootMargin: '80px' }).observe(host);
    this.resize();
  }

  async build(base) {
    const [gltf] = await Promise.all([new GLTFLoader().loadAsync(`${base}assets/phone.glb`), this.screen.init(), document.fonts?.ready]);
    this.phone = new THREE.Group(); this.parts = {};
    for (const o of [...gltf.scene.children]) {
      if (o.name === 'HeroStar') { this.star = o; continue; }
      this.parts[o.name] = { o, z: o.position.z }; this.phone.add(o);
    }
    const made = {};
    this.phone.traverse(m => {
      const n = m.isMesh && m.material.name.replace(/^LP /, '').replace(/\.\d+$/, '');
      if (FINISH[n]) m.material = made[n] ||= Object.assign(FINISH[n](), { name: n });
    });
    const scr = this.parts.Screen.o;
    scr.material = new THREE.MeshBasicMaterial({ map: this.tex, toneMapped: false });
    const gloss = scr.clone();                           // reflections only, added on top of the picture
    gloss.material = P({ color: 0, roughness: .06, metalness: 0, clearcoat: .6, clearcoatRoughness: .02, transparent: true, blending: THREE.AdditiveBlending, envMap: this.scene.environment, envMapIntensity: .035, depthWrite: false });
    gloss.position.set(0, 0, .012); gloss.raycast = () => {}; scr.add(gloss);
    scr.geometry.computeBoundingBox(); this.face = scr.geometry.boundingBox;
    this.pulse = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.halo.material.map, transparent: true, depthWrite: false, toneMapped: false }));
    this.pulse.raycast = () => {}; scr.add(this.pulse);
    this.star.position.set(0, 0, 0); this.starGroup = new THREE.Group(); this.starGroup.add(this.star);
    this.star.traverse(m => { if (m.isMesh) m.material = P({ color: '#e9e7ff', emissive: '#a9a4ff', emissiveIntensity: .55, roughness: .14, metalness: .2, clearcoat: 1, clearcoatRoughness: .05 }); });
    this.starGroup.add(this.halo);
    this.scene.add(this.phone, this.starGroup);
    this.screen.dirty = true;
    this.resize();
    await this.r.compileAsync(this.scene, this.cam);      // the graphics chip prepares its programs while the page stays usable
    this.last = performance.now();
    this.r.setAnimationLoop(t => this.frame(t));
    ['home', 'start', 'camera'].forEach(n => this.screen.load(n));
  }

  /** A photo studio around the phone: large soft lights on a dark indigo set. Only seen as reflections. */
  studio(r) {
    const s = new THREE.Scene(), box = (w, h, x, y, z, color, power) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
    };
    s.background = new THREE.Color('#0b0c1c');
    s.add(new THREE.Mesh(new THREE.SphereGeometry(40, 32, 16), new THREE.MeshBasicMaterial({ color: '#15163a', side: THREE.BackSide })));
    box(9, 22, -17, 4, 9, '#ffffff', 5.5); box(3, 26, 18, 0, 6, '#d9d6ff', 8); box(20, 7, 0, 19, 3, '#efeeff', 5);
    box(5, 20, 15, 3, -15, '#c3c0ff', 4.5); box(10, 18, -14, 2, -16, '#cfcbff', 4); box(26, 10, 0, -20, 0, '#4b46b8', 1.2); box(14, 3, 4, 9, 22, '#ffffff', 2.4);
    const pm = new THREE.PMREMGenerator(r), t = pm.fromScene(s, .012, .1, 100, { size: 256 }).texture; pm.dispose();
    return t;
  }

  glow() {
    const c = Object.assign(document.createElement('canvas'), { width: 256, height: 256 }), g = c.getContext('2d');
    const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    gr.addColorStop(0, 'rgba(214,211,255,.62)'); gr.addColorStop(.25, 'rgba(150,145,255,.22)'); gr.addColorStop(1, 'rgba(110,105,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    s.scale.setScalar(6.4);
    return s;
  }

  stars() {
    const n = 170, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { p[i * 3] = (Math.random() - .5) * 70; p[i * 3 + 1] = (Math.random() - .35) * 34; p[i * 3 + 2] = -8 - Math.random() * 26; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(p, 3));
    this.dust = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#cfcaff', size: .09, transparent: true, opacity: .55, depthWrite: false }));
    this.scene.add(this.dust);
  }

  resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix();
    this.vh = 2 * 45 * Math.tan(THREE.MathUtils.degToRad(13)); this.vw = this.vh * w / h;
    this.narrow = w < 860;
  }

  ray(e) {
    const b = this.r.domElement.getBoundingClientRect();
    const p = new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2);
    const rc = this.rc ||= new THREE.Raycaster(); rc.setFromCamera(p, this.cam);
    return rc.intersectObject(this.phone, true).filter(h => h.object.visible)[0];
  }

  /** One pixel on the page, in pixels of the phone's screen. */
  get scale() { return H * this.vh / (14.8 * this.phone.scale.y * this.host.clientHeight); }
  use(on) { this.using = on; this.r.domElement.style.touchAction = on ? 'none' : 'pan-y'; }

  events() {
    const el = this.r.domElement; let d = null;
    this.use(false);
    el.addEventListener('pointerdown', e => {
      const h = this.phone && this.ray(e); if (!h) { this.use(false); return; }
      d = { x: e.clientX, y: e.clientY, last: e.clientY, at: performance.now(), v: 0, yaw: this.spin.yaw, pitch: this.spin.pitch, mode: null, h }; el.setPointerCapture(e.pointerId);
    });
    el.addEventListener('pointermove', e => {
      if (d) {
        const dx = e.clientX - d.x, dy = e.clientY - d.y;
        if (!d.mode && Math.hypot(dx, dy) > 7) d.mode = this.onScreen(d.h) && Math.abs(dy) > Math.abs(dx) * 1.2 && this.screen.room() > 0 && !this.screen.sheet ? 'scroll' : 'turn';
        if (d.mode === 'turn') { this.spin.yaw = d.yaw + dx * .009; this.spin.pitch = Math.max(-.7, Math.min(.7, d.pitch + dy * .005)); this.hold = performance.now() + 2600; el.style.cursor = 'grabbing'; }
        if (d.mode === 'scroll') {
          const now = performance.now(), step = (d.last - e.clientY) * this.scale; this.screen.scrollBy(step);
          d.v = lerp(d.v, step * 16 / Math.max(4, now - d.at), .5); d.last = e.clientY; d.at = now;
        }
        return;
      }
      if (!this.phone || e.pointerType === 'touch') return;
      const h = this.ray(e);
      if (!h) this.use(false);
      el.style.cursor = !h ? '' : this.onScreen(h) && this.screen.hit(h.uv.x * W, h.uv.y * H) ? 'pointer' : 'grab';
    });
    el.addEventListener('pointerup', () => {
      if (d && !d.mode && this.onScreen(d.h)) { this.use(true); this.screen.tap(d.h.uv.x * W, d.h.uv.y * H); }
      if (d?.mode === 'scroll') { this.use(true); if (performance.now() - d.at < 60) this.screen.speed = d.v; }
      d = null; el.style.cursor = '';
    });
    el.addEventListener('pointercancel', () => { d = null; });
    // The wheel scrolls the story, until the phone is being used: then it scrolls the phone's screen under the pointer.
    el.addEventListener('wheel', e => {
      if (!this.using || !this.phone || e.ctrlKey) return;
      const h = this.ray(e), now = performance.now(); if (!h || !this.onScreen(h)) return;
      this.screen.speed = 0;
      if (this.screen.scrollBy(e.deltaY * (e.deltaMode ? 32 : 1) * this.scale * .8)) { this.wheeled = now; e.preventDefault(); } else if (now - (this.wheeled || 0) < 500) e.preventDefault();
    }, { passive: false });
    addEventListener('pointermove', e => { this.look.x = e.clientX / innerWidth - .5; this.look.y = e.clientY / innerHeight - .5; }, { passive: true });
  }

  onScreen(h) { return h.object === this.parts.Screen.o && h.uv; }

  /** Moves to one part of the story; the screen follows unless told not to. */
  setPose(name, screen) {
    if (POSES[name]) this.pose = name;
    if (screen) { this.use(false); this.screen.open(screen); }
    this.spin.yaw %= TURN;
  }

  frame(now) {
    const dt = Math.min(.12, (now - this.last) / 1000); this.last = now;
    if (!this.visible || document.hidden) return;
    const p = POSES[this.pose], v = this.v, k = calm ? 1 : 1 - Math.exp(-dt * 4.2);
    for (const a of ['yaw', 'pitch', 'roll', 'x', 'y', 's', 'open']) v[a] = lerp(v[a], p[a], k);
    for (let i = 0; i < 3; i++) v.star[i] = lerp(v.star[i], p.star[i], k * .7);
    if (!this.hold || now > this.hold) { this.spin.yaw = lerp(this.spin.yaw, 0, k * .5); this.spin.pitch = lerp(this.spin.pitch, 0, k * .5); }
    const t = calm ? 0 : now / 1000, g = this.phone, n = this.narrow;
    const size = n ? Math.min(.50, this.vw / 7.2 * .46) * (v.open > .02 ? lerp(1, .82, v.open) : 1) : Math.min(1, this.vw * .5 / 12);
    g.scale.setScalar(v.s * size);
    g.position.set((n ? 0 : v.x) * this.vw, (n ? .20 : v.y) * this.vh + Math.sin(t * .9) * .14, 0);
    const lx = calm ? 0 : this.look.x, ly = calm ? 0 : this.look.y;
    g.rotation.set(v.pitch + this.spin.pitch + ly * .10 + Math.sin(t * .7) * .012, v.yaw + this.spin.yaw + lx * .16 + Math.sin(t * .5) * .02, v.roll, 'YXZ');
    for (const [name, q] of Object.entries(this.parts)) q.o.position.z = q.z + (OPEN[name] || 0) * v.open;
    const chip = this.parts.Chip; chip.o.rotation.y = Math.PI * v.open; chip.o.position.x = (chip.x ??= chip.o.position.x) + 1.5 * v.open;
    this.parts.Board.o.rotation.y = this.parts.Battery.o.rotation.y = Math.PI * v.open;      // their parts face the back: turn them to be seen
    this.fill.intensity = 1.1 * v.open;
    const s = this.starGroup;
    s.position.set(g.position.x + v.star[0] * (n ? this.vw * 1.6 : Math.min(this.vw, 34)), g.position.y + v.star[1] * this.vh * (n ? .55 : 1), n ? -3 : -2.5);
    s.scale.setScalar(v.star[2] * (n ? .6 : 1));
    this.star.rotation.set(Math.sin(t * .6) * .16, Math.sin(t * .45) * .5, 0);
    this.halo.material.opacity = .5 + .16 * Math.sin(t * 1.3);
    this.dust.rotation.y = lx * .05; this.dust.position.y = (scrollY / innerHeight) * .5 % 6;
    if (this.screen.busy(now)) { this.screen.draw(now); this.tex.needsUpdate = true; }
    const w = this.screen.star(); this.pulse.visible = !!w;
    if (w) {
      const f = this.face, u = (f.max.x - f.min.x) / W;
      this.pulse.position.set(f.min.x + w[0] * u, f.max.y - w[1] * u, f.max.z + .02); this.pulse.scale.setScalar(w[2] * u);
      const m = this.pulse.material, b = w[3] ? THREE.NormalBlending : THREE.AdditiveBlending; m.blending = b; m.color.set(w[3] ? '#6E68F0' : '#ffffff');
      m.opacity = (w[3] ? .16 : .3) * (.6 + .4 * Math.sin(now / 1100));
    }
    this.r.render(this.scene, this.cam);
    this.place(v.open);
    this.pace(dt);
  }

  /** On a slower computer, draws fewer pixels rather than fewer frames. */
  pace(dt) {
    if (dt > .1) return;                                  // a hiccup or a covered window, not a slow computer
    const least = Math.max(1.25, Math.min(1.5, devicePixelRatio));
    this.slow = lerp(this.slow ?? .016, dt, .03); this.frames = (this.frames || 0) + 1;
    if (this.frames < 120 || this.slow < .028 || this.ratio <= least) return;
    this.ratio = Math.max(least, this.ratio - .5); this.frames = 0; this.slow = .016; this.r.setPixelRatio(this.ratio); this.resize();
  }

  place(open) {
    const w = this.host.clientWidth, h = this.host.clientHeight, a = this.tmp ||= new THREE.Vector3();
    for (const l of this.labels) {
      l.el.style.opacity = Math.max(0, (open - .75) * 4);
      l.el.style.visibility = open < .76 ? 'hidden' : 'visible';
      if (open < .76) continue;
      this.parts[l.part].o.localToWorld(a.set(...l.at)).project(this.cam);
      l.el.style.transform = `translate(${(a.x + 1) / 2 * w}px, ${(1 - a.y) / 2 * h}px)`;
    }
  }
}
