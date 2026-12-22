// The source page: system map, code tour, code viewer and reference tables.
import './ask-ui.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const REPO = 'https://github.com/whotiss/lumis/blob/main/';

const files = {};
const loading = Promise.all(['backend', 'app', 'ml'].map(async p => Object.assign(files, await (await fetch(`data/code-${p}.json`)).json())));

// ---------------------------------------------------------------- system map
const nodes = {
  app: ['Flutter app', 'Android and iPhone', 'Takes the photo, crops it to the square guide and shows the answer. It holds no medical logic: every sentence about a result comes from the server.', 'app/lib/api.dart'],
  api: ['FastAPI', 'Routes and rules', 'Checks the login, the consent version and the photo, runs both AIs side by side, applies the wording and saves the screening. It runs on Cloud Run in Singapore with 8 CPUs and 4 GB of memory, from 0 to 2 copies.', 'backend/app/routers/screenings.py'],
  model: ['Lumis model v3', 'Picks the condition', 'MedSigLIP turns the photo into numbers. A classifier scores the five conditions, and calibration makes the score honest. It runs in ONNX Runtime, with no TensorFlow or PyTorch on the server.', 'backend/app/ml/predictor.py'],
  words: ['Wording', 'Every result sentence', 'All result text lives in this one file, so it can be tested. It is checked for diagnostic words and for reading level.', 'backend/app/wording.py'],
  places: ['Clinic directory', '73 places', 'A checked file of dermatology practices in the Klang Valley, sorted by straight-line distance. The location comes in the request body and is never stored or logged.', 'backend/app/clinics.py'],
  claude: ['Claude Haiku 5.5', 'Anthropic, United States', 'Checks for skin and describes the photo. The server waits up to 4.5 seconds, then answers without it. It never chooses the condition or the confidence.', 'backend/app/ml/claude_check.py'],
  db: ['PostgreSQL', 'Neon, Singapore', 'Accounts, consent records and screenings. Deleting an account deletes its screenings too. Local tests use SQLite.', 'backend/app/models.py'],
  bucket: ['Photo bucket', 'Private storage', 'Holds a photo only if the person turned on "Keep my photos". Otherwise the photo is never written to storage.', 'backend/app/storage.py'],
  signup: ['Sign-up checks', 'Email code and Turnstile', 'A 6-digit code by email, a robot check from Cloudflare, and limits on repeated attempts. The code itself is never stored, only a keyed hash of it.', 'backend/app/verification.py'],
};
const node = id => `<button type="button" class="node" data-node="${id}"><b>${nodes[id][0]}</b><small>${nodes[id][1]}</small></button>`;
$('#mapd').innerHTML = `<div class="col"><p>Phone</p>${node('app')}</div><div class="col mid" data-wire="HTTPS"><p>Server, Google Cloud Run, Singapore</p>${['api', 'model', 'words', 'places'].map(node).join('')}</div><div class="col" data-wire="calls"><p>Outside services</p>${['claude', 'db', 'bucket', 'signup'].map(node).join('')}</div>`;
function explain(id) {
  const [n, , text, file] = nodes[id];
  $$('[data-node]').forEach(b => b.setAttribute('aria-pressed', b.dataset.node === id));
  $('#explain').innerHTML = `<h4>${n}</h4><p style="margin:8px 0 12px;max-width:75ch">${text}</p><button type="button" class="chip" data-file="${file}">Open ${file}</button>`;
}
$('#mapd').onclick = e => { const b = e.target.closest('[data-node]'); if (b) explain(b.dataset.node); };
$('#explain').onclick = e => { const b = e.target.closest('[data-file]'); if (b) { open(b.dataset.file); $('#code').scrollIntoView(); } };
explain('api');

// ---------------------------------------------------------------- tour
const stops = [
  ['1. Crop', 'The phone cuts the photo to the square on screen, so the server sees what the person framed.', 'app/lib/image_tools.dart', 'Uint8List _cropToFrame('],
  ['2. Send', 'The photo and the optional answers go to the server over HTTPS.', 'app/lib/api.dart', 'Future<Screening> createScreening('],
  ['3. Check consent', 'Nothing is analyzed until the person has agreed to the current notice.', 'backend/app/routers/screenings.py', 'if not has_current_consent(user):'],
  ['4. Start both AIs', 'Claude starts in the background while the Lumis model runs.', 'backend/app/routers/screenings.py', 'claude_job = _claude_pool.submit('],
  ['5. Pick the condition', 'Scores become a calibrated confidence and a band. Scabies can never be High.', 'backend/app/ml/predictor.py', 'def postprocess('],
  ['6. Skin gate', "Claude's answer can stop a photo with no skin in it. It is never used to pick a condition.", 'backend/app/ml/claude_check.py', 'def gate('],
  ['7. Choose the words', 'The band and the condition decide the headline and the advice.', 'backend/app/wording.py', 'def result_text('],
  ['8. Find a clinic', 'Straight-line distance from the person to each of the 73 places.', 'backend/app/clinics.py', 'def distance_km('],
];
$('#stops').innerHTML = stops.map(([t, d], i) => `<button type="button" data-i="${i}" aria-pressed="false"><b>${t}</b>${d}</button>`).join('');
$('#stops').onclick = e => { const b = e.target.closest('[data-i]'); if (!b) return; const s = stops[b.dataset.i]; open(s[2], s[3]); $$('#stops button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('#code').scrollIntoView({ block: 'nearest' }); };

// ---------------------------------------------------------------- viewer
const KEY = {
  py: /\b(def|class|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|import|from|as|with|try|except|finally|raise|lambda|yield|async|await|pass|break|continue|global|assert)\b/,
  dart: /\b(class|extends|final|const|var|void|return|if|else|for|while|in|new|this|super|import|async|await|static|late|required|null|true|false|try|catch|finally|throw|switch|case|enum|get|set|override|with|is|as|break|continue)\b/,
};
function paint(text, path) {
  const ext = path.split('.').pop(), py = ['py', 'ipynb'].includes(ext), dart = ext === 'dart', hash = py || ['yaml', 'txt', 'ini', 'example'].includes(ext) || /Dockerfile|ignore$/.test(path);
  if (ext === 'md') return text.split('\n').map(l => /^#/.test(l) ? `<span class="k">${esc(l)}</span>` : esc(l));
  const parts = [py ? /"""[\s\S]*?"""|'''[\s\S]*?'''/ : null, dart ? /'''[\s\S]*?'''|\/\*[\s\S]*?\*\// : null, hash ? /#[^\n]*/ : null, dart ? /\/\/[^\n]*/ : null, /"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'/];
  const re = new RegExp(parts.map(p => p ? `(${p.source})` : '(?!)()').join('|') + `|(${(py ? KEY.py : dart ? KEY.dart : /(?!)/).source})|(\\b\\d[\\d_.]*\\b)`, 'g');
  let out = '', last = 0;
  for (const m of text.matchAll(re)) {
    const t = m[0], c = /^("""|''')/.test(t) || /^(#|\/\/|\/\*)/.test(t) ? 'c' : /^["']/.test(t) ? 's' : /^\d/.test(t) ? 'n' : 'k';
    out += esc(text.slice(last, m.index)) + t.split('\n').map(x => `<span class="${c}">${esc(x)}</span>`).join('\n'); last = m.index + t.length;
  }
  return (out + esc(text.slice(last))).split('\n');
}
let current = '';
async function open(path, needle) {
  await loading;
  const f = files[path]; if (!f) return;
  const src = $('#src');
  if (current !== path) {
    current = path; $('#path').textContent = path; $('#note').textContent = f.note || ''; $('#gh').href = REPO + path;
    src.innerHTML = paint(f.text, path).map(l => `<div>${l || ' '}</div>`).join(''); src.scrollTop = 0; src.scrollLeft = 0;
  }
  $$('.hit', src).forEach(x => x.classList.remove('hit'));
  if (needle) {
    const n = needle.toLowerCase(), rows = f.text.split('\n').map((l, i) => l.toLowerCase().includes(n) ? i : -1).filter(i => i >= 0);
    rows.slice(0, 200).forEach(i => src.children[i].classList.add('hit'));
    if (rows.length) src.scrollTop = src.children[rows[0]].offsetTop - src.offsetTop - 60;
  }
  $$('#tree button').forEach(b => b.setAttribute('aria-current', b.dataset.p === path));
}
const groups = [
  ['Server', p => /^backend\/app\/[^/]+$/.test(p)], ['Server: AI', p => p.startsWith('backend/app/ml/')], ['Server: routes', p => p.startsWith('backend/app/routers/')],
  ['App', p => /^app\/lib\/[^/]+$/.test(p)], ['App: screens', p => p.startsWith('app/lib/screens/')], ['Notebooks, in run order', p => /^ml\/\d/.test(p)],
  ['Tests', p => /\/tests?\//.test(p)], ['Model settings and data', p => /^backend\/(models|app\/data)\//.test(p)], ['Deployment and the rest', () => true],
];
function tree(q = '') {
  const n = q.trim().toLowerCase(), used = new Set();
  const html = groups.map(([g, ok]) => {
    const l = Object.keys(files).filter(p => !used.has(p) && ok(p)); l.forEach(p => used.add(p));
    const m = l.filter(p => !n || p.toLowerCase().includes(n) || files[p].text.toLowerCase().includes(n));
    return m.length ? `<h4>${g}</h4>${m.map(p => `<button type="button" data-p="${p}" title="${p}" aria-current="${p === current}">${p.split('/').pop()}</button>`).join('')}` : '';
  }).join('');
  $('#tree').innerHTML = html || '<p class="small muted" style="padding:8px">No file has that text.</p>';
}
$('#tree').onclick = e => { const b = e.target.closest('[data-p]'); if (b) open(b.dataset.p, $('#q').value.trim() || undefined); };
$('#q').oninput = e => tree(e.target.value);
loading.then(() => { tree(); if (!current) open('backend/app/routers/screenings.py'); });

// ---------------------------------------------------------------- reference
const tbl = (h, r) => `<div class="scroll card"><table><thead><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${r.map(x => `<tr>${x.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const c = s => `<code>${s}</code>`;
const ref = {
  'API endpoints': () => tbl(['Request', 'What it does'], [
    ['POST /auth/register', 'Create an account, with consent to the current notice'], ['POST /auth/login', 'Sign in. The token is valid for 7 days.'],
    ['POST /auth/verify, POST /auth/verify/resend', 'Enter the email code, or ask for a new one'], ['GET /auth/options', 'Which sign-up checks are on'],
    ['GET /me, DELETE /me', 'Account details, or delete the account with every screening and photo'], ['PATCH /me/consent, POST /me/consent/accept', 'Change the optional choices, or agree to a new notice'],
    ['POST /screenings', 'Photo in; condition, band and explanation out'], ['GET /screenings, GET /screenings/{id}', 'History, or one screening'],
    ['GET /screenings/{id}/image', 'The photo, if the person kept it'], ['DELETE /screenings/{id}', 'Delete a screening and its photo'],
    ['GET /clinics, POST /clinics/nearby', 'All places A to Z, or nearest first'], ['GET /conditions, GET /consent', 'The five conditions, and the consent notice'],
    ['GET /model, GET /health', 'Model version and test results, and a health check']].map(([a, b]) => [c(a), b])) + '<p class="small muted" style="margin-top:14px">Asking for another person\'s screening returns "not found".</p>',
  Database: () => `<div class="erd">${[
    ['users', 'One row per account', [['id', 'primary key'], ['email', 'unique'], ['password_hash', 'Argon2id'], ['terms_version, terms_accepted_at', 'which notice was agreed to, and when'], ['adult_confirmed', '18 or older'], ['consent_storage, consent_location', 'optional choices, each with a date'], ['email_verified_at', 'when the code was entered'], ['verify_code_hash', 'keyed hash, never the code']]],
    ['screenings', 'One row per result', [['id', 'primary key'], ['user_id', 'deleted with the user'], ['predicted_condition_id', 'links to conditions'], ['confidence_value, band', 'calibrated score and its band'], ['probabilities', 'all five scores'], ['recommended_action', 'see a doctor, or monitor'], ['symptom_details', 'the three optional answers'], ['model_version', 'which model answered'], ['claude_check', "Claude's structured answer"], ['image_reference', 'empty unless photos are kept']]],
    ['conditions', 'Reference text for the five', [['id', 'same key as the model class'], ['name, plain_name', 'names shown to people'], ['about', 'what it is, in plain words'], ['typical_presentation', 'how it often looks'], ['general_guidance', 'general advice'], ['urgency_default', 'routine, or see a doctor']]]].map(([n, d, r]) => `<div class="card"><h4>${n}</h4><p class="small muted" style="margin:4px 0 10px">${d}</p><table>${r.map(([a, b]) => `<tr><td>${c(a)}</td><td>${b}</td></tr>`).join('')}</table></div>`).join('')}</div><p class="small muted" style="margin-top:14px">One user has many screenings, and each screening points to one condition. Clinics are a checked file, not a table. Locations have no column, because they are never stored.</p>`,
  Notebooks: () => tbl(['Notebook', 'What it does'], [['01_data_setup', 'Download DermNet'], ['02_clean_split', 'Map classes, remove duplicates, freeze the split'], ['03_train', 'Train MobileNetV2, EfficientNet-B0 and ResNet50'], ['04_calibrate', 'Make the confidence honest and set the bands'], ['04b_prior_adjustment', 'Malaysian case mix'], ['05_gradcam', 'Heatmaps of confident mistakes'], ['06_remove_nonskin', 'Find and remove images without skin'], ['07_skin_tone_labels', 'Label the test set by skin type'], ['07b_scin_tone_check', 'Check those labels against dermatologists'], ['08_final_test', 'One-time DermNet test of v1'], ['09_export', 'Export the model for the server'], ['10_photo_check', 'Photo check limits'], ['10a_scin_download', 'Phone photos, and v1 on them'], ['11_scin_split', 'Freeze the phone-photo split'], ['12_train_v2', 'Train v2'], ['13_calibrate_v2', 'Calibrate v2, which led to rejecting it'], ['14_final_test_v2', 'Never run, because v2 was rejected'], ['15_claude_check', 'Test the skin gate'], ['16_foundation_models', 'Compare MedSigLIP and Claude'], ['17_intake_questions', 'Can answers alone predict the condition?'], ['18_addons', 'Five extras, none adopted'], ['19_final_v3', 'Fit v3, one-time test, export'], ['20_speed_int8', 'A smaller model, which failed its rule'], ['21_claude_explain_check', 'Test the final Claude prompt'], ['22_claude_change_gate', 'Healthy-skin gate, not adopted'], ['23_claude_change_note', 'Healthy-skin note, not adopted']].map(([a, b]) => [`<button class="chip" type="button" data-nb="ml/${a}.ipynb">${a}</button>`, b])),
  'Built with': () => tbl(['Part', 'Technology', 'Why'], [['App', 'Flutter 3, Dart', 'One codebase for Android and iPhone'], ['Server', 'Python, FastAPI, SQLAlchemy, Pydantic', 'Typed, tested, and the model can change without an app update'], ['Model', 'MedSigLIP-448, scikit-learn, ONNX Runtime', 'A medical encoder and a small classifier that is easy to check'], ['Descriptions', 'Claude Haiku 5.5 with structured JSON', 'Fast, and limited to describing the photo'], ['Data', 'PostgreSQL 16 on Neon, Cloud Storage', 'Both in Singapore. The photo bucket is private.'], ['Hosting', 'Cloud Run, Cloud Build, Secret Manager', 'Costs nothing while idle, and secrets stay out of the code'], ['Training', 'Google Colab with a T4 GPU', 'Notebooks are in the repository, in run order'], ['iPhone build', 'Codemagic', 'A cloud Mac, so no Mac was needed'], ['Maps', 'OpenStreetMap', 'Open data that may be stored']]),
  'Security and privacy': () => `<div class="two top"><div class="card stack"><h4>Security</h4><ul class="plain">${['Passwords are stored as Argon2id hashes.', 'Login tokens last 7 days and are signed.', 'Email codes are stored only as keyed hashes.', 'A robot check protects sign-up, and rate limits slow down password guessing.', 'A model file must match its checksum or the server will not use it.', 'Secrets live in Secret Manager.'].map(x => `<li><svg class="star"><use href="#star"/></svg><span>${x}</span></li>`).join('')}</ul></div><div class="card stack"><h4>Privacy</h4><ul class="plain">${['Photos are analyzed and then dropped, unless the person chooses to keep them.', 'The photo also goes to Anthropic in the United States, and the notice says so.', 'Location is used once to sort the list, and never stored or logged.', 'A screening or the whole account can be deleted at any time.', 'If the notice changes, people must agree again before the next screening.'].map(x => `<li><svg class="star"><use href="#star"/></svg><span>${x}</span></li>`).join('')}</ul></div></div>`,
  'Tests and deployment': () => `<div class="two top"><div class="card stack"><h4>Tests</h4><p>227 server tests and 36 app tests pass.</p><p>They cover the API, every confidence band, the Claude rules, consent, languages, reading level, distances, sign-up checks and the server settings.</p><p>${c('python -m pytest -q')} runs the server tests, and ${c('flutter test')} runs the app tests.</p></div><div class="card stack"><h4>Deployment</h4><p>Cloud Build makes the server image, and Cloud Run serves it from Singapore. It scales to zero when nobody is using it, so the first screening after a quiet spell can take up to a minute.</p><button class="chip" type="button" data-nb="backend/deploy/README.md" style="width:max-content">Open the deployment guide</button></div></div>`,
};
const names = Object.keys(ref);
$('#rtabs').innerHTML = names.map(n => `<button type="button" role="tab">${n}</button>`).join('');
function show(i) { $$('#rtabs button').forEach((b, k) => { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; }); $('#rpane').innerHTML = ref[names[i]](); }
$$('#rtabs button').forEach((b, i) => { b.onclick = () => show(i); });
$('#rtabs').onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return; const b = $$('#rtabs button'), i = (b.indexOf(document.activeElement) + d + b.length) % b.length; show(i); b[i].focus(); };
$('#rpane').onclick = e => { const b = e.target.closest('[data-nb]'); if (b) { open(b.dataset.nb); $('#code').scrollIntoView(); } };
show(0);
