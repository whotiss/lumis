// Finds the best answer to a question about Lumis. No network, no page: it can be tested with Node.
const STOP = new Set(`a an the is are was were be been do does did to of in on at for and or it its this that these those
i you we they he she me my your our can could would should will with how what why when where who which from by as if there
have has had not no so just about lumis app tell explain please give show any some more than then them their use using used
work works get make made say says`.split(/\s+/));
const SAME = [
  ['accurate', 'accuracy', 'correct', 'right', 'reliable', 'trustworthy', 'precise'], ['cost', 'price', 'expensive', 'cheap', 'money', 'pay'],
  ['clinic', 'hospital', 'referral'], ['dermatologist', 'specialist'], ['speed', 'fast', 'quick', 'slow', 'latency', 'long', 'seconds'],
  ['dataset', 'data', 'images', 'pictures', 'photos', 'photo', 'image', 'picture'], ['tone', 'dark', 'darker', 'color', 'fitzpatrick', 'fair', 'fairness', 'bias', 'biased', 'race', 'complexion'],
  ['privacy', 'private', 'personal', 'pdpa', 'store', 'stored', 'save', 'saved', 'keep'], ['secure', 'security', 'hack', 'hacked', 'encrypt', 'encrypted', 'encryption'],
  ['limitation', 'limit', 'weakness', 'drawback', 'cannot', 'shortcoming'], ['future', 'next', 'roadmap', 'later'],
  ['chatgpt', 'gpt', 'gemini', 'llm', 'openai'], ['user', 'participant', 'people'], ['disease', 'condition', 'illness', 'diseases'],
  ['train', 'training', 'trained'], ['confidence', 'confident', 'sure', 'certain', 'certainty'], ['phone', 'mobile', 'smartphone', 'device'],
  ['malaysia', 'malaysian', 'local', 'kuala'], ['language', 'translate', 'translation', 'malay', 'chinese', 'tamil', 'bahasa'], ['cancer', 'melanoma', 'mole', 'moles', 'tumour', 'tumor'],
  ['healthy', 'normal'], ['database', 'postgres', 'postgresql', 'sql', 'tables', 'schema'], ['ringworm', 'tinea', 'fungal', 'fungus'], ['pimple', 'pimples', 'acne'],
  ['wrong', 'mistake', 'error', 'incorrect'], ['github', 'repo', 'repository', 'source'], ['doctor', 'physician'],
];
const stem = w => w.length > 4 ? w.replace(/(ations?|ings?|ed|ies|es|ly|s)$/, m => m === 'ies' ? 'y' : '') : w.replace(/s$/, '');
const group = new Map();
SAME.forEach((g, i) => g.forEach(w => group.set(stem(w), `~${i}`)));

export function words(text) {
  return text.toLowerCase().replace(/[’']/g, '').match(/[a-z0-9.]+/g)?.map(w => w.replace(/^\.+|\.+$/g, '')).filter(w => w && !STOP.has(w)).map(stem) || [];
}
// Every word of a phrase with its weight: small words count a little, so "how does it work" still means something.
function phrase(text) {
  const m = new Map();
  for (const w of text.toLowerCase().replace(/[’']/g, '').match(/[a-z0-9.]+/g) || []) {
    const s = stem(w.replace(/^\.+|\.+$/g, '')); if (!s) continue;
    m.set(group.get(s) || s, /^(a|an|the|is|are|do|does|did|it|its|in|of|to|you|your)$/.test(w) ? .12 : STOP.has(w) ? .4 : 1);
  }
  return m;
}
function alike(a, b) {
  let both = 0, all = 0;
  for (const [w, x] of a) { all += x; if (b.has(w)) both += x; }
  for (const x of b.values()) all += x;
  return all ? 2 * both / all : 0;
}
const expand = list => list.flatMap(w => group.has(w) ? [w, group.get(w)] : [w]);

class Index {
  constructor(docs) {                                  // docs: [{ fields: [[text, weight], ...] }]
    this.docs = docs.map(d => {
      const tf = new Map(); let len = 0;
      for (const [t, weight] of d.fields) for (const w of expand(words(t))) { tf.set(w, (tf.get(w) || 0) + weight); len += weight; }
      return { tf, len };
    });
    this.avg = this.docs.reduce((s, d) => s + d.len, 0) / this.docs.length;
    this.df = new Map();
    for (const d of this.docs) for (const w of d.tf.keys()) this.df.set(w, (this.df.get(w) || 0) + 1);
  }
  idf(w) { return Math.log(1 + (this.docs.length - (this.df.get(w) || 0) + .5) / ((this.df.get(w) || 0) + .5)); }
  search(text) {
    const q = [...new Set(expand(words(text)))];
    return this.docs.map((d, i) => {
      let s = 0;
      for (const w of q) { const f = d.tf.get(w); if (f) s += (w[0] === '~' ? .7 : 1) * this.idf(w) * f * 2.3 / (f + 1.3 * (.35 + .65 * d.len / this.avg)); }
      return { i, s };
    }).filter(r => r.s > 0).sort((a, b) => b.s - a.s);
  }
}

const SIMPLE = /\b(in (simple|plain|easy|basic|layman'?s?)( (words|terms|english|language))?|simply|simpler|simplify|like i'?m (5|five|ten|a kid)|eli5|for (a )?(kid|child|beginner)s?|briefly|in short|short answer|dumb it down|easier)\b/i;
const DETAIL = /\b((in|more|with|full|further) (more )?(details?|depth|technical)( terms)?|in[- ]depth|technically|elaborate|full (answer|explanation)|go deeper|deeper|long answer|tell me more|explain more|more info(rmation)?)\b/i;
const MEDICAL = /\b(do i have|have i got|i (have|got|think i have) (a |an |this |some )?(rash|spot|itch|bump|patch|lump|red|skin)|(my|on my) (rash|arm|leg|face|neck|hand|foot|feet|back|chest|scalp|son|daughter|baby|mole|itch)\b|what (cream|medicine|medication|treatment) (should|can|do)|diagnose me|how (do|can) i (treat|cure|get rid))/i;
const HELLO = /^\s*(hi|hello|hey|salam|good (morning|afternoon|evening)|yo)\b[\s!.]*$/i;
const THANKS = /^\s*(thanks?( you)?|thank u|ok(ay)?|cool|great|nice|terima kasih)\b[\s!.a-z]{0,12}$/i;

export class Ask {
  constructor(knowledge, report = []) {
    this.k = knowledge; this.report = report; this.last = null;
    this.ki = new Index(knowledge.map(e => ({ fields: [[e.q, 4], ...e.ask.map(a => [a, 3]), [e.simple, 1], [e.detail, .6]] })));
    this.phrases = knowledge.map(e => [e.q, ...e.ask].map(phrase));
    this.setReport(report);
  }

  /** Word search plus how close the question is to one of the phrasings written for each answer. */
  find(text) {
    const q = phrase(text), s = new Map(this.ki.search(text).map(h => [h.i, h.s]));
    return this.phrases.map((ps, i) => {
      const like = Math.max(...ps.map(p => alike(q, p)));
      return { i, like, s: (s.get(i) || 0) + 9 * like * like };
    }).filter(h => h.s > 0).sort((a, b) => b.s - a.s);
  }
  setReport(r) { this.report = r; this.ri = r.length ? new Index(r.map(p => ({ fields: [[p.h, 1.5], [p.t, 1]] }))) : null; }

  /** The way the person asked to be answered, if they said so. */
  mode(text) { return SIMPLE.test(text) ? 'simple' : DETAIL.test(text) ? 'detail' : null; }

  answer(text, preferred = 'simple') {
    const mode = this.mode(text) || preferred;
    if (HELLO.test(text)) return { kind: 'chat', mode, text: `Hello! Ask me anything about Lumis: what it does, how the AI works, how accurate it is, or how it was built.`, related: this.pick(['what', 'how', 'accuracy', 'claude']) };
    if (THANKS.test(text)) return { kind: 'chat', mode, text: `You're welcome. Anything else about Lumis?`, related: this.pick(['different', 'limitations', 'future']) };
    if (MEDICAL.test(text)) return { kind: 'medical', mode, text: `I can't look at skin or give medical advice. Please see a doctor or a pharmacist, and go soon if it is spreading, painful, bleeding or you feel unwell.\n\nI can explain what Lumis does and what the five conditions are.`, related: this.pick(['conditions', 'clinics', 'diagnosis']) };
    const bare = text.replace(SIMPLE, ' ').replace(DETAIL, ' ');
    if (!words(bare).filter(w => !/^(pleas|answer|word|it|again|bit|little|version)$/.test(w)).length && this.last && this.mode(text) && !/\b(work|lumis|app)\b/i.test(bare)) return this.entry(this.last, mode);   // "simpler", "more detail"
    const hits = this.find(bare), top = hits[0];
    const q = [...new Set(words(bare))];
    const known = q.filter(w => this.ki.df.has(w) || (group.has(w) && this.ki.df.has(group.get(w)))).length;
    const cover = top ? q.filter(w => { const d = this.ki.docs[top.i].tf; return d.has(w) || (group.has(w) && d.has(group.get(w))); }).length / (q.length || 1) : 0;
    const passages = this.passages(bare, 3);
    if (top && (top.like >= .62 || (top.s > 3.1 && (cover > .5 || (cover === .5 && top.like >= .3))))) {
      return { ...this.entry(this.k[top.i], mode, hits), passages, sources: hits.slice(0, 3).map(h => this.k[h.i]) };
    }
    if (passages.length && known >= 1 && passages[0].cover >= .6 && passages[0].s > 6) {
      this.last = null;
      return { kind: 'report', mode, passages, sources: hits.slice(0, 2).map(h => this.k[h.i]), related: hits.slice(0, 3).map(h => this.k[h.i]),
        text: `I don't have a written answer for that, but this part of the report covers it:\n\n> ${passages[0].t}`, ref: passages[0].s_ };
    }
    this.last = null;
    return { kind: 'none', mode, passages, sources: [], text: `I couldn't find that in the Lumis report or code, so I won't guess. Try asking it another way, or pick one of these.`,
      related: hits.length ? hits.slice(0, 3).map(h => this.k[h.i]) : this.pick(['what', 'how', 'accuracy']) };
  }

  passages(text, n) {
    if (!this.ri) return [];
    const q = [...new Set(words(text))];
    return this.ri.search(text).slice(0, n).map(h => {
      const p = this.report[h.i], d = this.ri.docs[h.i].tf;
      return { t: p.t, h: p.h, s_: p.s, s: h.s, cover: q.length ? q.filter(w => d.has(w) || (group.has(w) && d.has(group.get(w)))).length / q.length : 0 };
    });
  }

  entry(e, mode, hits) {
    this.last = e;
    const near = (hits || this.find(e.q)).map(h => this.k[h.i]).filter(x => x !== e);
    const same = this.k.filter(x => x !== e && x.topic === e.topic && !near.slice(0, 2).includes(x));
    return { kind: 'answer', mode, id: e.id, exact: !!e.exact, title: e.q, text: e[mode], ref: e.ref, related: [...near.slice(0, 2), ...same.slice(0, 1)], sources: [e], passages: [] };
  }
  pick(ids) { return ids.map(id => this.k.find(e => e.id === id)); }
}

/** What a local language model is given: the checked answer to say in its own words, and material around it. */
export function prompt(question, result, mode) {
  const main = (result.sources || [])[0], more = (result.sources || []).slice(1);
  const checked = result.kind === 'answer' && main ? `Q: ${main.q}\nA: ${main[mode]}${mode === 'simple' ? '' : `\nIn short: ${main.simple}`}` : '';
  const around = [...(checked ? more.slice(0, 1) : result.sources || []).map(e => `Q: ${e.q}\nA: ${e.simple}`), ...(result.passages || []).slice(0, checked ? 1 : 3).map(p => `Report, ${p.h}: ${p.t}`)].join('\n\n');
  return [
    { role: 'system', content: `You are the guide on the website of Lumis, a skin-screening aid app made as a student project. You explain it to visitors.

RULES
- Use only the text below. Add nothing: no new facts, reasons, examples, advice or opinions. Do not spell out a short name unless the text does.
- Keep every "not", "never" and "only". Copy numbers and names exactly.
- Lumis is not a diagnosis and not a registered medical device. Lumis's own model chooses the condition. Claude only checks that the photo shows skin and describes it; Claude never chooses the condition or changes the confidence.
- If the text does not answer the question, say only: "That isn't covered in the Lumis material."
- ${mode === 'simple' ? 'Answer in 2 to 4 short sentences, in everyday words.' : 'Answer fully but in under 170 words. Use short bullet points for lists.'} Start with the answer itself.

${checked ? `CHECKED ANSWER (say this in your own words)\n${checked}\n\nMORE` : 'TEXT'}\n${around}` },
    { role: 'user', content: question }];
}

/** False if a model's answer strays from what it was given: a number that is not in the text, the checked answer's main
 *  number missing, or a claim Lumis never makes. */
export function faithful(text, messages, result) {
  if (result?.kind === 'answer') {                       // a checked answer exists: its main number must be there, and "not covered" is wrong
    const key = result.text.replace(/,/g, '').match(/\d+(\.\d+)?/)?.[0];
    if (/isn't covered/i.test(text) || (key && /\d/.test(text) && !text.replace(/,/g, '').includes(key))) return false;
  }
  const given = messages.map(m => m.content).join(' ').replace(/,/g, ''), said = text.replace(/,/g, '').replace(/^\s*\d+\.\s/gm, '');
  if ((said.match(/\d+(\.\d+)?/g) || []).some(n => !new RegExp(`(^|[^\\d.])${n.replace('.', '\\.')}(?!\\d|\\.\\d)`).test(given))) return false;
  return said.replace(/([.!?])\s/g, '$1\n').split('\n').every(s => /\b(not|never|no|cannot|can't|isn't|doesn't|does not|without|instead|rather)\b/i.test(s) || !(
    /\bclaude\b[^,;]{0,60}\b(choos|decid|pick|diagnos|predict|classif|identif|determin)\w*/i.test(s) || /\blumis\b[^,;]{0,40}\b(is|as) (considered |classed as |regarded as )?an? (registered |certified |approved )?(medical device|diagnosis)\b/i.test(s) ||
    /\b(lumis|it|app)\b[^,;]{0,20}\b(can )?(diagnose|cure)s?\b/i.test(s)));
}
