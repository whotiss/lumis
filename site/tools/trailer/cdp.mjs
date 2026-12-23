// Small helper: launch a visible Chrome with a fresh profile and talk to it over CDP.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
for (const g of ['SIGTERM', 'SIGINT']) process.on(g, () => process.exit(1));
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export async function launch({ port = 9333, w = 1440, h = 900, extra = [] } = {}) {
  const prof = mkdtempSync(join(tmpdir(), 'lumis-cdp-'));
  const ch = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', [`--remote-debugging-port=${port}`, `--user-data-dir=${prof}`,
    '--no-first-run', '--no-default-browser-check', `--window-size=${w},${h}`, '--window-position=-1980,10',
    '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', ...extra, 'about:blank'], { stdio: 'ignore' });
  let list;
  for (let i = 0; i < 60; i++) { try { list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); if (list.find(t => t.type === 'page')) break; } catch {} await sleep(250); }
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(), listeners = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } else if (d.method) listeners.forEach(f => f(d)); };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = (expr, ms = 20000) => Promise.race([send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }).then(d => d.result?.exceptionDetails ? 'ERR ' + JSON.stringify(d.result.exceptionDetails).slice(0, 300) : d.result?.result?.value), sleep(ms).then(() => 'HUNG')]);
  await send('Page.enable'); await send('Runtime.enable');
  /* every run made a fresh profile of about 100 MB and left it behind: remove it again, even when a script exits right after close() */
  const clean = () => { for (let i = 0; i < 12; i++) { try { rmSync(prof, { recursive: true, force: true }); return; } catch { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 250); } } };
  process.on('exit', () => { ch.kill(); clean(); });
  const close = () => { try { ws.close(); } catch {} ch.kill(); };
  return { send, ev, close, on: f => listeners.push(f), pid: ch.pid };
}
// Summarise a CDP CPU profile: top self time by function and file.
export function topSelf(profile, n = 25) {
  const self = new Map(); const byId = new Map(profile.nodes.map(x => [x.id, x]));
  const dt = profile.timeDeltas; const samples = profile.samples;
  for (let i = 0; i < samples.length; i++) { const nd = byId.get(samples[i]); const cf = nd.callFrame; const k = `${cf.functionName || '(anon)'} ${cf.url.split('/').pop()}:${cf.lineNumber + 1}`; self.set(k, (self.get(k) || 0) + (dt[i] || 0) / 1000); }
  return [...self].sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => `${v.toFixed(0).padStart(6)} ms  ${k}`);
}
