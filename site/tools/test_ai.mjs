// Tries the local model on real questions, the same way the Ask Lumis panel uses it, and flags any number in an answer
// or claim that the panel would refuse (it then shows the written answer).  node site/tools/test_ai.mjs [model]   (Ollama must be running)
import { readFileSync } from 'node:fs';
import knowledge from '../data/knowledge.js';
import { Ask, faithful, prompt } from '../js/ask-engine.js';
const model = process.argv[2] || 'llama3.2:3b', show = process.argv.includes('-v');
const ask = new Ask(knowledge, JSON.parse(readFileSync(new URL('../data/report.json', import.meta.url))));
const list = [['What is Lumis?', 'simple'], ['How accurate is it?', 'simple'], ['How accurate is it?', 'detail'], ['Does it work on dark skin?', 'detail'], ['What does Claude do in Lumis?', 'simple'],
  ['Why did you reject model v2?', 'detail'], ['Is my photo stored?', 'simple'], ['What is MedSigLIP?', 'detail'], ['How many people tested the app?', 'simple'], ['What was the SUS score?', 'simple'],
  ['Can it detect skin cancer?', 'simple'], ['How does the confidence work?', 'detail'], ['What dataset did you use?', 'detail'], ['How much does it cost to run?', 'simple'], ['What are the limitations?', 'detail'],
  ['What happens if the photo has no skin?', 'simple'], ['How fast is it?', 'simple'], ['Explain the architecture', 'detail'], ['Is it a medical device?', 'simple'], ['What would you do next?', 'simple'],
  ['Is it a medical device?', 'detail'], ['Does Claude decide the result?', 'simple'], ['Can Lumis diagnose me?', 'simple'], ['What does SCIN stand for?', 'simple'], ['Is it better than a dermatologist?', 'simple'], ['Who wrote the Malay text?', 'detail'],
  ['What was the flaw in question T2b?', 'simple'], ["Why wasn't T2b piloted first?", 'detail'], ['Did people understand Low confidence?', 'detail']];
let bad = 0, first = 0, total = 0;
for (const [q, mode] of list) {
  const r = ask.answer(q, mode), msgs = prompt(q, r, mode), t0 = performance.now();
  const res = await fetch('http://127.0.0.1:11434/api/chat', { method: 'POST', body: JSON.stringify({ model, stream: true, keep_alive: '30m', messages: msgs, options: { temperature: 0, num_ctx: 4096 } }) });
  let text = '', t1 = 0, buf = '', end; const dec = new TextDecoder();
  for await (const c of res.body) { t1 ||= performance.now(); buf += dec.decode(c, { stream: true }); const l = buf.split('\n'); buf = l.pop(); for (const x of l) if (x) { const o = JSON.parse(x); text += o.message.content; if (o.done) end = o; } }
  const ok = faithful(text, msgs, r);
  if (!ok) bad++;
  first += t1 - t0; total += performance.now() - t0;
  console.log(`${ok ? 'ok     ' : 'REFUSED'} ${((performance.now() - t0) / 1000).toFixed(1)}s ${end.prompt_eval_count}tok [${r.kind} ${r.id || ''}] ${q} (${mode})`);
  if (show || !ok) console.log(text.trim().replace(/^/gm, '      '));
}
console.log(`${list.length - bad} of ${list.length} answers stay with the facts; the rest would be replaced by the written answer. First word after ${(first / list.length / 1000).toFixed(1)} s, whole answer ${(total / list.length / 1000).toFixed(1)} s on average.`);
