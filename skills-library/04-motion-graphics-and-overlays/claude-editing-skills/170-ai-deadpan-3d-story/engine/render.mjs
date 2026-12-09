// node render.mjs <reel-slug> <work-dir> still t1,t2,... [scale]   |   node render.mjs <reel-slug> <work-dir> video [scale] [from] [to]
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
const here = path.dirname(fileURLToPath(import.meta.url)), assets = path.resolve(here, 'assets/rocketbox');
const [slug, work, mode, a3, a4, a5] = process.argv.slice(2); const scale = +(mode === 'still' ? a4 : a3) || 1; const W = Math.round(1080 * scale / 2) * 2, H = Math.round(1920 * scale / 2) * 2, FPS = 30;
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png' };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/files.json') { const o = {}; for (const d of fs.readdirSync(assets, { withFileTypes: true })) if (d.isDirectory()) o[d.name] = fs.readdirSync(path.join(assets, d.name)); s.writeHead(200, { 'Content-Type': 'application/json' }); return s.end(JSON.stringify(o)); }
  const base = u.startsWith('/assets/') ? assets : u.startsWith('/work/') ? path.resolve(work) : here, f = path.join(base, u.replace(/^\/(assets|work)\//, '/'));
  if (!f.startsWith(base) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'Content-Type': mime[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(s);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', headless: true, args: ['--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--no-sandbox'] });
const p = await b.newPage({ viewport: { width: W, height: H } });
p.on('pageerror', (e) => { console.error('PAGE', e.stack ?? e); process.exit(1); }); p.on('console', (m) => { if (!/404/.test(m.text())) console.log('>', m.text().slice(0, 3000)); });
await p.goto(`http://127.0.0.1:${srv.address().port}/lib/stage.html?reel=${slug}&w=${W}&h=${H}`); await p.waitForFunction(() => window.ready, null, { timeout: 240000 });
const shot = async (t, q) => Buffer.from(await p.evaluate(([t, q]) => { window.draw(t); return document.querySelector('canvas').toDataURL('image/jpeg', q).slice(23); }, [t, q]), 'base64');
if (mode === 'still') { for (const t of a3.split(',')) { fs.writeFileSync(path.join(work, `still_${(+t).toFixed(2).padStart(5, '0')}.jpg`), await shot(+t, .92)); } }
else {
  const dur = await p.evaluate(() => window.duration), f0 = Math.round((+a4 || 0) * FPS), f1 = Math.round((+a5 || dur) * FPS);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-vf', 'scale=in_range=full:out_range=tv,format=yuv420p', path.join(work, process.env.OUT ?? 'picture.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = f0; i < f1; i++) { if (!ff.stdin.write(await shot(i / FPS, .97))) await new Promise((r) => ff.stdin.once('drain', r)); if ((i - f0) % 90 === 89) console.log(i + 1, '/', f1, ((Date.now() - t0) / (i - f0 + 1)).toFixed(0), 'ms/frame'); }
  ff.stdin.end(); await new Promise((r) => ff.on('exit', r));
}
await b.close(); srv.close();
