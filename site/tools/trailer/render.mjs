// Films the trailer. Needs the site running:  python site/tools/serve.py 8090
//   node render.mjs --sheet out.jpg --times 0.5,1,1.5 [--cols 4 --w 480]     a quick look
//   node render.mjs --out film.mp4 --ffmpeg path/to/ffmpeg.exe [--from 0 --to 19]   the picture, without sound
import { launch, sleep } from './cdp.mjs';
import { createServer } from 'node:http';
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const a = {}; process.argv.slice(2).forEach((v, i, L) => { if (v.startsWith('--')) a[v.slice(2)] = L[i + 1]?.startsWith('--') ? '1' : L[i + 1]; });
const base = a.base || 'http://localhost:8090/tools/trailer/film.html', port = +(a.port || 9571), t0 = Date.now(), errors = [];
const b = await launch({ port, w: 1280, h: 760, extra: ['--force_high_performance_gpu', '--force-device-scale-factor=1', '--mute-audio'] });
b.on(d => { if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description?.slice(0, 400)); if (d.method === 'Runtime.consoleAPICalled' && /warn|error/.test(d.params.type)) errors.push(d.params.args.map(x => x.value || x.description).join(' ').slice(0, 300)); });
await b.send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
await b.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
await b.send('Page.navigate', { url: base });
const stop = (m, c = 2) => { console.log(m, errors.slice(0, 6).join('\n')); b.close(); process.exit(c); };
for (let i = 0; ; i++) { const r = await b.ev('window.filmReady?1:window.filmError||0'); if (r === 1) break; if (typeof r === 'string') stop('STOP ' + r); if (i > 300) stop('STOP: the stage did not open'); await sleep(100); }
console.log('stage open', ((Date.now() - t0) / 1000).toFixed(1), 's', await b.ev("(()=>{const g=document.createElement('canvas').getContext('webgl');const e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"));
if (a.sheet) {
  const r = await b.ev(`film.sheet([${a.times}],${a.cols || 4},${a.w || 480},${a.samples || 6})`, 170000);
  if (typeof r !== 'string' || r.length < 2000) stop('STOP ' + r); writeFileSync(a.sheet, Buffer.from(r, 'base64')); stop(`sheet ${a.sheet} ${((Date.now() - t0) / 1000).toFixed(0)} s, errors ${errors.length}`, 0);
}
const FPS = 60, f0 = Math.round((a.from || 0) * FPS), f1 = Math.round((a.to || 19.5) * FPS);
const ff = spawn(a.ffmpeg, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '60', '-i', 'pipe:0', '-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
  '-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '18', '-b:v', '0', '-maxrate', '45M', '-bufsize', '90M', '-spatial-aq', '1', '-temporal-aq', '1', '-bf', '3', '-g', '60', '-profile:v', 'high',
  '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', a.out], { stdio: ['pipe', 'inherit', 'inherit'] });
const srv = createServer((q, s) => {
  s.setHeader('Access-Control-Allow-Origin', '*'); s.setHeader('Access-Control-Allow-Headers', '*'); if (q.method !== 'POST') return s.end();
  const parts = []; q.on('data', d => parts.push(d)); q.on('end', () => { const d = Buffer.concat(parts); if (d.length !== 1920 * 1080 * 4) { s.statusCode = 500; return s.end(); } ff.stdin.write(d, () => s.end('ok')); });
}).listen(port + 1000, '127.0.0.1');
let subs = 0; const t1 = Date.now();
for (let f = f0; f < f1; f++) { const r = await b.ev(`film.send(${f},'http://127.0.0.1:${port + 1000}/',${a.samples || 10})`, 60000); if (typeof r !== 'number') { ff.stdin.end(); stop(`STOP at frame ${f}: ${r}`); } subs += r; if ((f - f0) % 120 === 119) console.log(f + 1, 'of', f1, ((Date.now() - t1) / (f - f0 + 1)).toFixed(0), 'ms a frame'); }
ff.stdin.end(); await new Promise(r => ff.on('close', r)); srv.close();
stop(`FILM ${a.out}: ${f1 - f0} frames, ${subs} exposures, ${((Date.now() - t0) / 1000).toFixed(0)} s, errors ${errors.length}`, 0);
