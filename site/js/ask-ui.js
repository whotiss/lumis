// The Ask Lumis panel, the same on every page. Answers come from data/knowledge.js and data/report.json, in the browser.
// If Ollama runs on this computer with a model installed, it can word the answers instead, from the same material.
import knowledge from '../data/knowledge.js';
import { Ask, faithful, prompt } from './ask-engine.js';

const OLLAMA = 'http://127.0.0.1:11434', LOCAL = ['localhost', '127.0.0.1'].includes(location.hostname);
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`(.+?)`/g, '<code>$1</code>');
function rich(text) {
  return text.split(/\n{2,}/).map(b => {
    const out = []; let list = null;
    for (const l of b.split('\n')) {
      const m = l.match(/^\s*(?:([-*•])|(\d+)\.)\s+(.*)/);
      if (m) { const tag = m[1] ? 'ul' : 'ol'; if (!list || list.tag !== tag) out.push(list = { tag, li: [] }); list.li.push(m[3]); }
      else if (l.startsWith('> ')) { out.push(`<blockquote>${inline(l.slice(2))}</blockquote>`); list = null; }
      else if (l.trim()) { out.push(`<p>${inline(l)}</p>`); list = null; }
    }
    return out.map(o => o.tag ? `<${o.tag}>${o.li.map(x => `<li>${inline(x)}</li>`).join('')}</${o.tag}>` : o).join('');
  }).join('');
}
const X = '<svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></svg>', WIDE = '<svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 15v5h-5M4 4l6 6M20 20l-6-6"/></svg>';
const STAR = '<svg class="star" viewBox="0 0 100 100" aria-hidden="true"><path d="M50,4 C52,40 60,48 96,50 C60,52 52,60 50,96 C48,60 40,52 4,50 C40,48 48,40 50,4 Z"/></svg>';

const ask = new Ask(knowledge);
let mode = 'simple', model = null, loaded = false, opener = null, running = null;
try { mode = localStorage.lumisMode || 'simple'; } catch { /* private window */ }

document.body.insertAdjacentHTML('beforeend', `
<button class="btn main fab" type="button">${STAR}Ask Lumis</button>
<aside class="drawer" role="dialog" aria-label="Ask Lumis" aria-hidden="true">
  <header>${STAR}<h3>Ask Lumis</h3><button class="icon wide" type="button" aria-label="Make larger or smaller">${WIDE}</button><button class="icon x" type="button" aria-label="Close">${X}</button></header>
  <div class="modes"><span class="muted">Answers</span><button type="button" data-m="simple">Simple</button><button type="button" data-m="detail">Detailed</button><label hidden><input type="checkbox" checked> Local AI</label></div>
  <div class="log" aria-live="polite"></div>
  <form class="askform"><input name="q" autocomplete="off" aria-label="Your question" placeholder="Ask anything about Lumis"><button class="btn main" type="submit">Ask</button></form>
</aside>`);
const el = document.querySelector('.drawer'), log = el.querySelector('.log'), input = el.querySelector('input[name=q]'), ai = el.querySelector('.modes label');

function setMode(m) { mode = m; try { localStorage.lumisMode = m; } catch { /* private window */ } el.querySelectorAll('[data-m]').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === m)); }
async function prepare() {
  if (loaded) return; loaded = true;
  try { ask.setReport(await (await fetch(new URL('../data/report.json', import.meta.url))).json()); } catch { /* the written answers still work */ }
  if (!LOCAL) return;
  try {
    const r = await (await fetch(`${OLLAMA}/api/tags`, { signal: AbortSignal.timeout(1500) })).json();
    model = r.models?.map(m => m.name).find(n => !/embed/.test(n)) || null;
    if (model) {
      fetch(`${OLLAMA}/api/chat`, { method: 'POST', body: JSON.stringify({ model, messages: [], keep_alive: '2h' }) }).catch(() => {});   // load it now, so the first answer is quick
      ai.hidden = false; ai.title = `Answers worded by ${model}, running on this computer`;
    }
  } catch { /* no local AI on this computer */ }
}
const ready = () => prepare();

export function openAsk(question) {
  if (!document.body.classList.contains('asking')) opener = document.activeElement;
  document.body.classList.add('asking'); el.setAttribute('aria-hidden', 'false');
  const p = ready();
  if (!log.children.length && !question) hello();
  if (question) p.then(() => send(question)); else input.focus({ preventScroll: true });
}
export function closeAsk() { document.body.classList.remove('asking'); el.setAttribute('aria-hidden', 'true'); opener?.focus?.({ preventScroll: true }); }

const chips = list => `<div class="chips">${list.filter(Boolean).map(e => `<button class="chip" type="button" data-q="${esc(e.q)}">${esc(e.q)}</button>`).join('')}</div>`;
function add(html, cls = 'it') { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; log.append(d); return d; }
function show(d) { log.scrollTo({ top: d.offsetTop - log.offsetTop - 14, behavior: 'smooth' }); }
function hello() { add(`<div class="txt"><p>Hello. I can explain Lumis in simple words or in full detail. Ask me anything, or start here:</p></div>${chips(ask.pick(['what', 'how', 'accuracy', 'claude', 'skintone', 'privacy']))}`); }

async function send(q) {
  running?.abort();
  const mine = add(esc(q), 'me'), r = ask.answer(q, mode), d = add('');
  const useAI = model && ai.querySelector('input').checked && !r.exact && ['answer', 'report'].includes(r.kind);
  const other = r.mode === 'simple' ? 'detail' : 'simple';
  const finish = (text, by) => {
    d.innerHTML = `<div class="txt">${rich(text)}</div><div class="meta">${r.ref ? `<span>${/^\d/.test(r.ref) ? `Report ${esc(r.ref)}` : esc(r.ref)}</span>` : ''}${by ? `<span>${esc(by)}</span>` : ''}${by?.startsWith('Worded') ? '<button type="button" class="check">Checked answer</button>' : ''}${r.kind === 'answer' ? `<button type="button" data-q="${esc(ask.last?.q || r.title)}" data-as="${other}">${other === 'detail' ? 'More detail' : 'Simpler words'}</button>` : ''}</div>${chips(r.related || [])}`;
    const c = d.querySelector('.check'); if (c) c.onclick = () => finish(r.text, 'Written answer, checked against the report');
  };
  show(mine);
  if (!useAI) return finish(r.text);
  d.innerHTML = '<div class="txt"><p class="muted">Thinking on this computer...</p></div>';
  const stop = running = new AbortController(); let text = '';
  const messages = prompt(q, r, r.mode);
  try {
    const res = await fetch(`${OLLAMA}/api/chat`, { method: 'POST', signal: stop.signal, body: JSON.stringify({ model, stream: true, keep_alive: '2h', messages, options: { temperature: 0, num_ctx: 4096 } }) });
    if (!res.ok) throw new Error(res.status);
    const rd = res.body.pipeThrough(new TextDecoderStream()).getReader(); let buf = '';
    for (;;) {
      const { value, done } = await rd.read(); if (done) break;
      buf += value; const lines = buf.split('\n'); buf = lines.pop();
      for (const l of lines) if (l.trim()) text += JSON.parse(l).message?.content || '';
      d.innerHTML = `<div class="txt">${rich(text)}</div>`;
    }
    if (!text.trim()) throw new Error('empty');
    if (faithful(text, messages, r)) finish(text, `Worded by ${model} on this computer`); else finish(r.text, 'Written answer');   // the model strayed from its facts
  } catch (e) { if (e.name !== 'AbortError') finish(r.text); else d.remove(); }
}

setMode(mode);
document.querySelector('.fab').onclick = () => openAsk();
el.querySelector('.x').onclick = closeAsk;
el.querySelector('.wide').onclick = () => el.classList.toggle('wide');
el.querySelectorAll('[data-m]').forEach(b => { b.onclick = () => { if (mode === b.dataset.m) return; setMode(b.dataset.m); if (ask.last && log.children.length) send(ask.last.q); }; });
el.querySelector('form').onsubmit = e => { e.preventDefault(); const q = input.value.trim(); if (q) { input.value = ''; send(q); } };
log.addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (!b) return; if (b.dataset.as) { const keep = mode; mode = b.dataset.as; send(b.dataset.q); mode = keep; } else send(b.dataset.q); });
document.addEventListener('click', e => { const b = e.target.closest('[data-ask]'); if (b) openAsk(b.dataset.ask || undefined); });
document.addEventListener('submit', e => { if (e.target.matches('[data-askform]')) { e.preventDefault(); const i = e.target.querySelector('input'), q = i.value.trim(); i.value = ''; openAsk(q || undefined); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('asking')) { e.stopPropagation(); closeAsk(); } });

/** The full list of questions, by topic, for the ask section. */
export function topics(host) {
  const by = new Map(); for (const e of knowledge) if (e.id !== 'site') (by.get(e.topic) || by.set(e.topic, []).get(e.topic)).push(e);
  const order = ['Basics', 'How it works', 'Confidence', 'The model', 'Data', 'Results', 'Fairness', 'Claude', 'Safety', 'Privacy', 'Technology', 'People', 'Project', 'Limits', 'Conditions'];
  host.innerHTML = order.filter(t => by.has(t)).map(t => `<div><h4>${t}</h4><ul>${by.get(t).map(e => `<li><button type="button" data-ask="${esc(e.q)}">${esc(e.q)}</button></li>`).join('')}</ul></div>`).join('');
}
