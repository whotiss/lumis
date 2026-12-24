// Small HTML charts. Numbers come from docs/readme/make_charts.py, which holds the report's verified figures.
const V1 = 'var(--v1)', CL = 'var(--claude)', V3 = 'var(--v3)', SOFT = 'var(--soft)';
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tip = t => `data-tip="${esc(t)}"`;

const legend = items => `<div class="legend">${items.map(([n, c]) => `<span><i style="background:${c}"></i>${n}</span>`).join('')}</div>`;
const table = (head, rows) => `<details class="table"><summary>View as table</summary><div class="scroll"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${i ? ' class="num"' : ''}>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`;
const frame = (title, sub, body, note = '') => `<figure class="chart wait"><figcaption><h4>${title}</h4>${sub ? `<p class="small muted">${sub}</p>` : ''}</figcaption>${body}${note ? `<p class="small muted">${note}</p>` : ''}</figure>`;

function bars({ series, groups, max = 100, unit = '%', big = false, lab }) {
  const num = v => v.toFixed(1) + unit;
  return `<div class="bars${big ? ' big' : ''}"${lab ? ` style="--lab:${lab}"` : ''}>${groups.map(([label, sub, vals, shown]) => `<div class="g"><div class="l">${label}${sub ? `<small>${sub}</small>` : ''}</div><div class="b">${vals.map((v, k) =>
    `<div class="bar" ${tip(`${series[k][0]}, ${label}: ${shown ? shown[k] : num(v)}`)}><i style="--w:${v / max};--c:${series[k][1]}"></i>${shown ? shown[k] : num(v)}</div>`).join('')}</div></div>`).join('')}</div>`;
}
const barTable = (series, groups, unit = '%') => table(['', ...series.map(s => s[0])], groups.map(([l, s, v, shown]) => [l + (s ? ` (${s})` : ''), ...v.map((x, k) => shown ? shown[k] : x.toFixed(1) + unit)]));

function dumbbell(names, colors, rows) {
  return legend(names.map((n, i) => [n, colors[i]])) + `<div class="dumb">${rows.map(([label, sub, a, b]) => `<div class="g"><div class="l bars"><div class="l">${label}<small>${sub}</small></div></div><div class="t">
    <em style="left:${Math.min(a, b)}%;width:${Math.abs(a - b)}%"></em>${[a, b].map((v, i) => `<i style="left:${v}%;--c:${colors[i]}" ${tip(`${names[i]}, ${label}: ${v}%`)}></i><b style="left:${v}%;transform:translateX(${v === Math.min(a, b) ? -80 : -20}%)">${v.toFixed(1)}%</b>`).join('')}</div></div>`).join('')}</div>`
    + table(['', ...names], rows.map(([l, s, a, b]) => [`${l} (${s})`, a + '%', b + '%']));
}

const three = [['Model v1', V1], ['Claude asked directly', CL], ['Model v3 (live)', V3]];

export const charts = {
  backbones() {
    const s = [['Average sensitivity', V3], ['Accuracy', SOFT]], g = [['MobileNetV2', '2.26 M parameters', [63.4, 61.7]], ['EfficientNet-B0', '4.06 M, chosen', [68.0, 65.4]], ['ResNet50', '23.60 M', [65.9, 66.4]]];
    return frame('Three networks, same training', 'DermNet validation images', legend(s) + bars({ series: s, groups: g }) + barTable(s, g));
  },
  gap() {
    return frame('The same model on two kinds of photo', '972 DermNet clinical images and 517 SCIN phone-photo cases',
      dumbbell(['Clinical photos', 'Phone photos'], [SOFT, V1], [['Accuracy', 'right condition', 65.5, 37.7], ['Average sensitivity', 'all five count equally', 66.1, 37.2], ['Rated High', 'share of photos', 32.3, 7.0]]));
  },
  v2() {
    const s = [['Accuracy', SOFT], ['Average sensitivity', V3]], g = [['Always say eczema', '0 of 19 tinea caught', [63.6, 20.0]], ['Model v1', '6 of 19 tinea caught', [37.2, 46.7]], ['Model v2', '3 of 19 tinea caught', [64.5, 35.6]], ['Model v2b', '2 of 19 tinea caught', [52.9, 35.0]]];
    return frame('Higher accuracy, worse model', '121 phone-photo validation cases', legend(s) + bars({ series: s, groups: g, lab: '158px' }) + barTable(s, g));
  },
  encoder() {
    const s = [['Model v1', V1], ['Claude asked directly', CL], ['MedSigLIP + classifier', V3]], g = [['Accuracy', '', [37.1, 60.2, 76.1]], ['Average sensitivity', '', [34.5, 55.0, 67.0]], ['Tinea caught', '', [32, 35, 65]]];
    return frame('Five-fold cross-validation', '482 phone-photo cases used for development', legend(s) + bars({ series: s, groups: g }) + barTable(s, g));
  },
  addons() {
    const rows = [['Wider regularization', 3.9, -1.0, 12.3], ['Average all photos of a case', -2.4], ['Small neural network', -1.1], ["User's answers", -0.7, -2.7, 1.0], ["Claude's own pick", -3.3, -6.5, -0.1]];
    const x = v => (v + 8) / 22 * 100, f = v => (v > 0 ? '+' : '') + v.toFixed(1);
    return frame('Change in average sensitivity, in points', 'Lines show the 95% interval where one was reported', `<div class="bars forest" style="--lab:158px">${rows.map(([n, v, a, b]) => `<div class="g"><div class="l">${n}</div><div class="t"><span class="zero" style="left:${x(0)}%"></span>${a !== undefined ? `<em style="left:${x(a)}%;width:${x(b) - x(a)}%"></em>` : ''}<i style="left:${x(v)}%" ${tip(`${n}: ${f(v)} points${a !== undefined ? `, interval ${f(a)} to ${f(b)}` : ''}`)}></i><b style="left:${x(v)}%">${f(v)}</b></div></div>`).join('')}</div>`
      + table(['Add-on', 'Change', '95% interval'], rows.map(([n, v, a, b]) => [n, f(v), a !== undefined ? `${f(a)} to ${f(b)}` : 'Not reported'])), 'Dashed line: no change. An add-on needed its whole interval above zero.');
  },
  final() {
    const g = [['Accuracy', '121 cases', [45.5, 55.4, 69.4]], ['Average sensitivity', 'all five count equally', [48.5, 64.5, 65.7]]];
    return frame('The one-time test', '121 phone-photo cases that no model was trained on', legend(three) + bars({ series: three, groups: g, big: true }) + barTable(three, g), 'v3 beats v1 by 13.2 to 34.7 points in accuracy (95% interval).');
  },
  percondition() {
    const g = [['Acne', '10 cases', [60.0, 90.0, 90.0]], ['Eczema', '77 cases', [44.2, 57.1, 71.4]], ['Tinea', '19 cases', [42.1, 36.8, 63.2]], ['Psoriasis', '13 cases', [46.2, 38.5, 53.8]], ['Scabies', '2 cases', [50.0, 100.0, 50.0]]];
    return frame('Share of each condition found', 'The same 121 cases. Scabies has two, so one case is 50 points.', legend(three) + bars({ series: three, groups: g }) + barTable(three, g));
  },
  bands() {
    const row = (name, parts) => `<div class="stack" style="gap:7px"><p class="small" style="color:var(--ink)">${name}</p><div class="seg">${parts.map(([n, w, r, c, t]) => `<div style="--w:${w};--c:${c};--t:${t}" ${tip(`${n}: ${w}% of photos, right ${r}% of the time`)}>${n}</div>`).join('')}</div><div class="segnote">${parts.map(([, w, r]) => `<div style="--w:${w}">${r}% right</div>`).join('')}</div></div>`;
    return frame('How often each band is right', 'Width is the share of photos in that band', row('Model v3 on 121 phone-photo cases', [['High', 67.8, 87.8, '#4C46D1', '#fff'], ['Low', 32.2, 30.8, '#D9D6F8', '#1C1B3A']])
      + table(['Band', 'Share of photos', 'Right'], [['High', '67.8%', '87.8%'], ['Low', '32.2%', '30.8%']]));
  },
  skin() {
    return frame('Accuracy by skin type', "Phone-photo test cases, grouped by dermatologists' skin-type estimates", dumbbell(['Model v1', 'Model v3'], [V1, V3], [['Types I to II', '43 cases', 58.1, 67.4], ['Types III to IV', '54 cases', 42.6, 79.6], ['Types V to VI', '16 cases', 31.2, 56.2]]));
  },
  classes() {
    const d = [['Eczema', 1998], ['Psoriasis', 1677], ['Tinea', 1472], ['Acne', 855], ['Scabies', 490]].map(([n, v]) => [n, '', [v], [v.toLocaleString('en-US')]]);
    const s = [['Images', V3]];
    return frame('DermNet: 6,492 clinical images', 'Professional photos, after cleaning', bars({ series: s, groups: d, max: 1998, big: true, lab: '84px' }));
  },
  scin() {
    const d = [['Eczema', 385], ['Psoriasis', 66], ['Tinea', 93], ['Acne', 51], ['Scabies', 8]].map(([n, v]) => [n, '', [v], [String(v)]]);
    return frame('SCIN: 603 phone-photo cases', '1,268 photos people took of their own skin', bars({ series: [['Cases', V3]], groups: d, max: 385, big: true, lab: '84px' }));
  },
  time() {
    const p = v => v / 6 * 100;
    return frame('Seconds from upload', 'Medians and usual range on the live server', `<div class="lanes"><div class="g"><div class="l bars"><div class="l">Photo check</div></div><div class="t"><i style="width:4px;--c:${V3}"></i><b style="left:14px">milliseconds</b></div></div>
      <div class="g"><div class="l bars"><div class="l">Lumis model v3</div></div><div class="t"><i style="width:${p(2.5)}%;--c:${V3}"></i><i style="left:${p(2.5)}%;width:${p(1.7)}%;--c:${SOFT}"></i><b style="left:calc(${p(4.2)}% + 8px)">2.5 to 4.2 s</b></div></div>
      <div class="g"><div class="l bars"><div class="l">Claude Haiku 5.5</div></div><div class="t"><i style="width:${p(1.93)}%;--c:${CL}"></i><b style="left:calc(${p(1.93)}% + 8px)">1.93 s</b></div></div>
      <div class="ax"><span>0 s</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6 s</span></div></div>`, 'A whole screening takes a median of 4.10 s. Claude finishes first, so its description adds no waiting.');
  },
  tasks() {
    const g = [['Screened sample photo A', 21], ['Screened sample photo B', 21], ['Found a nearby clinic', 21], ['Would see a doctor after Low', 20], ['Explained Low by the strict rule', 14]].map(([n, v]) => [n, '', [v], [`${v} of 21`]]);
    return frame('What 21 people managed to do', 'In person, 20 December 2026', bars({ series: [['Participants', V3]], groups: g, max: 21, big: true, lab: '176px' }));
  },
};

/** Fills every element that names a chart, and grows the bars when it scrolls into view. */
export function drawCharts(root = document) {
  const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.remove('wait'); seen.unobserve(e.target); } }), { threshold: .2 });
  root.querySelectorAll('[data-chart]').forEach(el => { el.innerHTML = charts[el.dataset.chart](); seen.observe(el.firstElementChild); });
  const t = Object.assign(document.createElement('div'), { id: 'tip' }); document.body.append(t);
  document.addEventListener('pointermove', e => {
    const m = e.target.closest?.('[data-tip]');
    t.style.opacity = m ? 1 : 0; if (!m) return;
    t.textContent = m.dataset.tip;
    t.style.left = Math.max(8, Math.min(innerWidth - t.offsetWidth - 10, e.clientX + 14)) + 'px'; t.style.top = Math.max(8, e.clientY - t.offsetHeight - 14) + 'px';
  });
}
