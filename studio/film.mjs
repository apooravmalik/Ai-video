// Films the player frame by frame in a hidden browser.
// Usage: node studio/film.mjs <episode folder> <frames folder> <width> <height> <every nth> <from> <to>
import fs from 'fs';
import http from 'http';
import path from 'path';
import {chromium} from 'playwright';

const [, , ep, dir, W, H, step, from, to] = process.argv, web = path.join(ep, 'build/web');
const types = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wav': 'audio/wav'};
const server = http.createServer((q, r) => {
  const p = path.join(web, q.url === '/' ? 'index.html' : decodeURIComponent(q.url));
  if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'content-type': types[path.extname(p)] || 'application/octet-stream'}); fs.createReadStream(p).pipe(r);
});
await new Promise(ok => server.listen(0, ok));
// CHROME=/path/to/chrome uses that browser. SOFTWARE_GL=1 is for machines without a graphics card.
const args = process.env.SOFTWARE_GL ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : ['--ignore-gpu-blocklist', '--enable-gpu'];
const browser = await chromium.launch({executablePath: process.env.CHROME || undefined, args});
const page = await browser.newPage();
page.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exitCode = 1; });
await page.route('https://cdn.jsdelivr.net/npm/three@0.186.1/**', r => r.fulfill({path: 'node_modules/three/' + r.request().url().split('@0.186.1/')[1], contentType: 'text/javascript'}));
await page.route('https://fonts.g*/**', r => r.abort());
await page.addInitScript(() => { window.__filming = true; });
await page.goto(`http://localhost:${server.address().port}/`);
await page.waitForFunction(() => window.exportFrame, {timeout: 60000});
const total = await page.evaluate(() => window.totalFrames), t0 = Date.now();
fs.mkdirSync(dir, {recursive: true});
let done = 0;
for (let g = +from; g < Math.min(+to, total); g += +step) {
  const out = path.join(dir, String(g).padStart(4, '0') + '.jpg');
  if (fs.existsSync(out)) continue; // carry on where a stopped run left off
  const url = await page.evaluate(async ([g, w, h]) => { await exportFrame(g, w, h); return document.querySelector('canvas').toDataURL('image/jpeg', .94); }, [g, +W, +H]);
  fs.writeFileSync(out + '.part', Buffer.from(url.split(',')[1], 'base64')); fs.renameSync(out + '.part', out); done++;
}
console.log('FILMED', done, 'frames,', Math.round((Date.now() - t0) / Math.max(1, done)), 'ms each');
await browser.close(); server.close();
