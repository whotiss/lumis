import { drawCharts } from './charts.js';
import { topics } from './ask-ui.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
drawCharts();
topics($('#topics'));

// ---------------------------------------------------------------- the 3D phone and the story beside it
const shown = [['welcome', 'Welcome'], ['login', 'Log in'], ['consent', 'Consent'], ['create_account', 'Create account'], ['check_email', 'Email code'], ['home', 'Home'], ['start', 'What are you checking?'], ['nothing_visible', 'Nothing visible'], ['camera', 'Camera'], ['camera_front', 'Front camera'], ['review_A_cam', 'Check your photo'], ['questions', 'Questions'], ['analyzing', 'Analyzing'], ['result_A', 'Result: High'], ['result_B', 'Result: Low'], ['pdf_A', "Doctor's PDF"], ['clinics', 'Dermatologists'], ['map', 'Full map'], ['history', 'History'], ['conditions', 'Conditions'], ['condition_eczema', 'About eczema'], ['settings', 'Settings'], ['problem', 'No skin detected']];
let phone = null, active = null, picked = null;
const story = $('.story'), steps = $$('.step');
const labels = $$('.anno').map(el => {
  const b = $('div', el), side = el.dataset.side;
  b.style.cssText = side === 'left' ? 'right:18px;top:-20px' : side === 'top' ? 'right:-30px;bottom:20px' : 'left:-24px;top:34px';
  return { el, part: el.dataset.part, at: el.dataset.at.split(',').map(Number) };
});
const onScreen = (n, label) => { $('#screenname').textContent = label; };

(async () => {
  try {
    const { LumisPhone } = await import('./phone3d.js');
    $('#phone').classList.add('loading');
    phone = new LumisPhone($('#phone'), { onScreen, labels });
    window.lumisPhone = phone;
    await phone.ready;
    $('#phone').classList.remove('loading');
    phone.screen.onLook = lookNow; lookNow();
    if (active) phone.setPose(active.dataset.pose, active.dataset.screen);
  } catch (e) {                                          // no WebGL: a flat picture of the app instead
    console.warn('3D phone unavailable:', e);
    $('#phone').classList.remove('loading');
    $('#phone').innerHTML = '<img class="fallback" src="assets/app/en_dark/home.webp" alt="The Lumis home screen">';
    phone = null;
  }
})();

const near = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting || active === e.target) return;
  active = e.target;
  story.classList.toggle('deep', active.dataset.pose !== 'hero');
  const s = picked || active.dataset.screen; picked = null;
  phone?.setPose(active.dataset.pose, s);
}), { rootMargin: '-48% 0px -48% 0px' });
steps.forEach(s => near.observe(s));
$('#restart').onclick = () => { if (phone) { phone.screen.reset(); phone.screen.open('welcome'); } };
const lookNow = () => { const [l, t] = phone.screen.look.split('_'); $('#pdark').setAttribute('aria-pressed', t === 'dark'); $('#plight').setAttribute('aria-pressed', t === 'light'); $('#plang').value = l; };
$('#pdark').onclick = () => phone?.screen.setTheme('dark'); $('#plight').onclick = () => phone?.screen.setTheme('light'); $('#plang').onchange = e => phone?.screen.setLang(e.target.value);

$('#strip').innerHTML = shown.map(([id, n]) => `<button type="button" data-open="${id}"><img src="assets/app/thumbs/${id}.webp" alt="" loading="lazy" width="392" height="846">${n}</button>`).join('');
$('#strip').onclick = e => {
  const b = e.target.closest('[data-open]'); if (!b) return;
  const hero = steps[0]; picked = b.dataset.open;
  if (active === hero) { phone?.setPose('hero', picked); picked = null; }
  active = active === hero ? active : null;
  hero.scrollIntoView();
};

// ---------------------------------------------------------------- sunrise
const dawn = $('.dawn');
function sun() {
  const r = dawn.getBoundingClientRect(), t = -r.top / (r.height - innerHeight);
  dawn.style.setProperty('--sun', Math.max(0, Math.min(1, (t - .15) / .55)).toFixed(3));
}
addEventListener('scroll', sun, { passive: true }); addEventListener('resize', sun); sun();

// ---------------------------------------------------------------- confidence demo: the server's own wording (backend/app/wording.py)
const star = $('#dstar'), score = $('#dscore'), scab = $('#dscab');
function demo() {
  const v = +score.value / 100, s = scab.checked, high = v >= .64 && !s, name = s ? 'Scabies' : 'Eczema';
  $('#dval').textContent = v.toFixed(2);
  $('#dband').textContent = high ? 'High confidence' : 'Low confidence';
  $('#dhead').textContent = high ? `This looks most like ${name}.` : `Possibly ${name}, but Lumis isn't sure.`;
  $('#dadv').textContent = s ? 'Scabies needs to be confirmed and treated by a doctor, and it can spread to others, so please see a doctor soon. Scabies is never shown as High, whatever the score.'
    : high ? 'If it does not improve, spreads, or worries you, please see a doctor.' : "Lumis is not sure about this result, so please don't rely on it. Have it checked by a doctor, ideally a dermatologist.";
  star.style.fill = high ? '#FFFFFF' : '#7672C9'; star.style.opacity = high ? 1 : .45 + v * .5;
  star.style.filter = high ? `drop-shadow(0 0 ${14 + v * 16}px #B9B5FF) drop-shadow(0 0 6px #D6D3FF)` : 'none';
}
score.oninput = scab.onchange = demo; demo();

// ---------------------------------------------------------------- model steps
const bar = $('#model .tabs'), panes = $$('#model .pane');
const tabNames = ['1. First model', '2. Phone photos', '3. A shortcut', '4. Medical encoder', '5. Add-ons', '6. Final test'];
bar.innerHTML = tabNames.map((t, i) => `<button type="button" role="tab" id="mt${i}" aria-controls="mp${i}">${t}</button>`).join('');
const tabs = $$('button', bar);
panes.forEach((p, i) => { p.id = `mp${i}`; p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', `mt${i}`); });
let tab = 0;
function openTab(i) { tab = i; const b = tabs[i]; if (bar.scrollWidth > bar.clientWidth) bar.scrollTo({ left: b.offsetLeft - bar.offsetLeft - 18 }); tabs.forEach((b, k) => { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; }); panes.forEach((p, k) => { p.hidden = k !== i; }); }
tabs.forEach((b, i) => { b.onclick = () => openTab(i); });
bar.onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); openTab((tab + d + 6) % 6); tabs[tab].focus(); } };
openTab(0);

// ---------------------------------------------------------------- presentation: arrow keys move through the page and the model steps
const slides = $$('[data-slide]'); let at = 0, moved = false;
const top = el => el.getBoundingClientRect().top + scrollY;
const label = () => { $('#pname').textContent = slides[at].id === 'model' ? `Model, step ${tab + 1} of 6` : slides[at].dataset.slide; };
function where() { const y = scrollY + innerHeight * .45; at = 0; slides.forEach((s, i) => { if (top(s) <= y) at = i; }); label(); }
function goTo(i) {
  at = Math.max(0, Math.min(slides.length - 1, i)); moved = false; label();
  const s = slides[at], extra = s.offsetHeight - innerHeight;
  scrollTo({ top: top(s) + (s.classList.contains('step') ? extra / 2 : s === dawn ? extra * .9 : 0) });
}
function move(d) {
  if (moved) where();                                    // the presenter scrolled by hand: carry on from there
  if (slides[at].id === 'model' && tab + d >= 0 && tab + d < 6) { openTab(tab + d); goTo(at); return; }
  if (slides[at + d]?.id === 'model') openTab(d > 0 ? 0 : 5);
  goTo(at + d);
}
function present(on) {
  where();
  document.body.classList.toggle('present', on);
  if (on) document.documentElement.requestFullscreen?.().catch(() => {}); else if (document.fullscreenElement) document.exitFullscreen();
  goTo(at);
}
$('#present').onclick = () => present(true); $('#pend').onclick = () => present(false); $('#pprev').onclick = () => move(-1); $('#pnext').onclick = () => move(1);
document.addEventListener('fullscreenchange', () => { if (!document.body.classList.contains('present')) return; if (document.fullscreenElement) goTo(at); else present(false); });
for (const t of ['wheel', 'touchmove']) addEventListener(t, () => { moved = true; }, { passive: true });
addEventListener('scroll', () => { if (moved && document.body.classList.contains('present')) where(); }, { passive: true });
addEventListener('keydown', e => {
  if (e.target.matches?.('input, textarea') || document.body.classList.contains('asking') || e.ctrlKey || e.altKey || e.metaKey) return;
  const on = document.body.classList.contains('present');
  if (e.key === 'p' || e.key === 'P') present(!on);
  else if (on && ['ArrowRight', 'PageDown'].includes(e.key)) { e.preventDefault(); move(1); }
  else if (on && ['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); move(-1); }
  else if (on && e.key === 'Escape') present(false);
});
