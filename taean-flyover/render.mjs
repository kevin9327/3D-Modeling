// Render the flyover to MP4: node render.mjs <width> <height> <out.mp4> [fps]
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { start } from './server.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [w, h] = [+process.argv[2] || 1920, +process.argv[3] || 1080];
const out = process.argv[4] || `flyover_${w}x${h}.mp4`;
const fps = +process.argv[5] || 30;
const port = 8800 + Math.floor(Math.random() * 100);
const srv = await start(port);
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const PAGE = process.env.PAGE || "scene/index.html";
const page = await browser.newPage({ viewport: { width: w, height: h } });
page.on('pageerror', (e) => console.error('[page error]', e.message));
await page.goto(`http://localhost:${port}/${PAGE}${PAGE.includes("?") ? "&" : "?"}w=${w}&h=${h}`);
await page.waitForFunction('window.READY === true', null, { timeout: 180000 });
const duration = await page.evaluate(() => window.DURATION);
const n = Math.round(duration * fps);
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < n; i++) {
  await page.evaluate((t) => window.setTime(t), i / fps);
  const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  if (i % 30 === 0) console.log(`${out}: frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
await browser.close(); srv.close();
console.log('done', out);
