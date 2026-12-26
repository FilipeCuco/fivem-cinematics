// Draws the moving graphics as transparent pictures, for cut.py:   node overlays.mjs overlays.json <folder>
// overlays.json: { "items": [ { "id": "repair", "kind": "label", "count": 42, "text": "REPAIR IT", "small": "..." }, ... ] }     (assets/overlays.example.json)
// Every item becomes <folder>/<id>/0000.png, 0001.png ... The kinds are in assets/overlays/overlay.html.
// Needs Node 22 and Chrome, Edge, Brave or Chromium (or BROWSER=<path>). It runs without a window, with an empty profile of its own.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { pathToFileURL } from 'node:url';

const [, , file, folder] = process.argv;
if (!file || !folder) { console.error('node overlays.mjs overlays.json <folder>'); process.exit(2); }
const env = process.env, places = [env.BROWSER, ...[env.PROGRAMFILES, env['PROGRAMFILES(X86)'], env.LOCALAPPDATA].filter(Boolean).flatMap(p => ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe', 'BraveSoftware/Brave-Browser/Application/brave.exe', 'Chromium/Application/chrome.exe'].map(q => path.join(p, q))),
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'];
const browser = places.find(p => p && fs.existsSync(p));
if (!browser) { console.error('no Chrome, Edge, Brave or Chromium found; set BROWSER to one'); process.exit(1); }

const list = JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '')).items, rest = ms => new Promise(r => setTimeout(r, ms));
const page = pathToFileURL(path.join(import.meta.dirname, '..', 'assets', 'overlays', 'overlay.html')).href, profile = fs.mkdtempSync(path.join(os.tmpdir(), 'cinekit-'));
const b = spawn(browser, ['--headless', '--disable-gpu', '--disable-extensions', '--disable-component-update', '--disable-background-networking', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--no-first-run', '--no-default-browser-check',
  '--hide-scrollbars', '--remote-debugging-port=0', `--user-data-dir=${profile}`, page], { stdio: 'ignore' });
let bad = 0;
try {
  let port; // the browser writes the port it has taken into its profile
  for (let i = 0; i < 80 && !port; i++) { await rest(150); try { port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch { } }
  if (!port) throw new Error('the browser did not start');
  let tab; for (let i = 0; i < 40 && !tab; i++) { tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === 'page' && p.url.includes('overlay.html')); if (!tab) await rest(150); }
  const ws = new WebSocket(tab.webSocketDebuggerUrl), wait = new Map(); let n = 0;
  await new Promise((r, x) => { ws.onopen = r; ws.onerror = x; });
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait.get(m.id)?.(m); wait.delete(m.id); } };
  const call = (method, params = {}) => new Promise((r, x) => { wait.set(++n, m => m.error ? x(new Error(`${method}: ${m.error.message}`)) : r(m.result)); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async expression => { const r = await call('Runtime.evaluate', { expression, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description?.split('\n')[0] || 'script error'); return r.result.value; };
  await call('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await call('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  for (let i = 0; i < 40 && await js('typeof show') !== 'function'; i++) await rest(100);
  for (const o of list) {
    if (!/^[\w-]+$/.test(o.id)) throw new Error(`"${o.id}" cannot be the name of a folder`);
    const dir = path.join(folder, o.id), count = o.count || { label: 42, end: 90, flash: 16 }[o.kind] || 60;
    fs.mkdirSync(dir, { recursive: true });
    for (const old of fs.readdirSync(dir)) if (/^\d{4}\.png$/.test(old)) fs.unlinkSync(path.join(dir, old));
    for (let f = 0; f < count; f++) {
      await js(`show(${JSON.stringify(o.kind)}, ${f}, ${JSON.stringify({ ...o, count })})`);
      fs.writeFileSync(path.join(dir, `${String(f).padStart(4, '0')}.png`), Buffer.from((await call('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64'));
    }
    console.log(`${o.id}: ${o.kind}, ${count} pictures`);
  }
} catch (e) { console.error('overlays:', e.message); bad = 1; }
const over = new Promise(r => b.on('exit', r)); b.kill(); await Promise.race([over, rest(3000)]);
try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { }
process.exit(bad);
