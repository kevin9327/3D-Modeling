// node snap.mjs t1,t2,... [w h] -> build/snap_<t>.jpg
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { start } from './server.mjs';
const ts = (process.argv[2] || '0').split(',').map(Number);
const w = +process.argv[3] || 1280, h = +process.argv[4] || 720;
const srv = await start(8766);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: w, height: h } });
p.on('console', (m) => console.log('[page]', m.text())); p.on('pageerror', (e) => console.log('[err]', e.message));
await p.goto(`http://localhost:8766/${process.env.PAGE || "scene/index.html"}${(process.env.PAGE||"").includes("?") ? "&" : "?"}w=${w}&h=${h}${process.env.Q || ""}`);
await p.waitForFunction('window.READY === true', null, { timeout: 120000 });
for (const t of ts) { const t0 = Date.now(); await p.evaluate((t) => window.setTime(t), t); await p.screenshot({ path: `build/snap_${t}.jpg`, quality: 85 }); console.log('t', t, Date.now() - t0, 'ms'); }
await b.close(); srv.close();
