#!/usr/bin/env node
// Render one HTML page into slides, single frames, a labelled contact strip or a video. Every frame is a function of
// time, so any second can be re-shot on its own and always comes out the same.
//
//   node render.mjs slides <page.html> --out <dir> [--size 1080x1920]
//   node render.mjs frame  <page.html> --t 3.2 --out frame.jpg
//   node render.mjs strip  <page.html> --out strip.jpg [--every 1]        # small frames with their second
//   node render.mjs check  <page.html>                                    # same second twice -> same pixels?
//   node render.mjs video  <page.html> --out film.mp4 [--fps 30] [--workers 3] [--redo 4-6.5]
//
// The page sets window.FILM = { duration, render(t), slides: [{ id, t }] }. render(t) draws second t and may return a
// promise. It must not use Date, performance.now, unseeded Math.random or CSS animations. `slides` lists the seconds
// that also work as still slides. Mark every text element with data-text, so slides.json gets its box for check_post.py.
//
// Needs Google Chrome, ffmpeg, and playwright-core in the folder you run this from (npm i playwright-core).
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const HOST = 'http://film.localhost';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.wasm': 'application/wasm', '.glb': 'model/gltf-binary', '.mp4': 'video/mp4' };
const CHUNK_SECONDS = 2;

export function parseArgs(argv) {
  const [mode, page, ...rest] = argv;
  const o = {};
  for (let i = 0; i < rest.length; i += 2) {
    if (!rest[i].startsWith('--') || rest[i + 1] === undefined) throw new Error(`expected --name value, got: ${rest[i]}`);
    o[rest[i].slice(2)] = rest[i + 1];
  }
  const m = /^(\d+)x(\d+)$/.exec(o.size || '1080x1920');
  if (!m) throw new Error(`--size must look like 1080x1920, got ${o.size}`);
  return { mode, page, ...o, w: +m[1], h: +m[2] };
}

/** Split [0, duration) into chunks of whole frames: [{ i, from, to }], `to` excluded. */
export function chunks(duration, fps, seconds = CHUNK_SECONDS) {
  const total = Math.round(duration * fps), size = Math.max(1, Math.round(seconds * fps)), out = [];
  for (let from = 0, i = 0; from < total; from += size, i++) out.push({ i, from, to: Math.min(from + size, total) });
  return out;
}

/** Which chunks to shoot: all when the source changed, only those touching --redo when given, else the missing ones. */
export function pending(list, { fps, sameSource, redo, exists }) {
  if (redo) {
    const m = /^([\d.]+)-([\d.]+)$/.exec(redo);
    if (!m || +m[1] >= +m[2]) throw new Error(`--redo must look like 4-6.5, got ${redo}`);
    return list.filter(c => !exists(c) || (c.from < +m[2] * fps && c.to > +m[1] * fps));
  }
  return sameSource ? list.filter(c => !exists(c)) : list;
}

/** True when the page still loads what it loaded for the finished chunks: no file changed, appeared or went missing. */
export function sameFiles(before, now, hashOf) {
  return Object.keys(now).every(f => f in before) && Object.entries(before).every(([f, h]) => hashOf(f) === h);
}
const hashFile = f => (fs.existsSync(f) ? crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex') : null);

function loadChromium() {
  const req = createRequire(pathToFileURL(path.join(process.cwd(), 'x.js')));
  for (const name of ['playwright-core', 'playwright']) {
    try { return req(name).chromium; } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
  }
  throw new Error(`playwright-core not found from ${process.cwd()}. Run: npm i playwright-core`);
}

async function openPage(browser, file, w, h, problems, served = {}) {
  const dir = path.dirname(file);
  const page = await (await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })).newPage();
  page.setDefaultTimeout(60000);
  page.on('pageerror', e => problems.push(`page error: ${e.message}`));
  page.on('console', m => { if (m.type() === 'error') problems.push(`console: ${m.text()}`); });
  await page.route('**/*', r => {
    const u = new URL(r.request().url());
    if (['data:', 'blob:'].includes(u.protocol)) return r.continue();
    if (u.origin !== HOST) { problems.push(`blocked network request: ${u.href.slice(0, 120)} (save the file next to the page)`); return r.abort(); }
    if (u.pathname === '/favicon.ico') return r.fulfill({ status: 204, body: '' });
    const f = path.resolve(dir, '.' + decodeURIComponent(u.pathname));
    if (!f.startsWith(dir + path.sep) || !fs.existsSync(f)) { problems.push(`missing file: ${u.pathname}`); return r.fulfill({ status: 404, body: '' }); }
    served[f] ??= hashFile(f);
    return r.fulfill({ contentType: TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream', body: fs.readFileSync(f) });
  });
  await page.goto(`${HOST}/${encodeURIComponent(path.basename(file))}`);
  await page.waitForFunction(() => window.FILM, null, { timeout: 20000 })
    .catch(() => { throw new Error(['the page never set window.FILM', ...problems].join('\n  ')); });
  await page.evaluate(() => document.fonts.ready);
  const film = await page.evaluate(() => ({ duration: FILM.duration, slides: FILM.slides || [], ok: typeof FILM.render === 'function' }));
  if (!film.ok || !(film.duration > 0)) throw new Error('window.FILM needs duration (seconds) and render(t)');
  return { page, film };
}

async function shoot(page, t, opts = { type: 'jpeg', quality: 95 }) {
  await page.evaluate(async t => { await FILM.render(t); await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); }, t);
  return page.screenshot(opts);
}

const textBoxes = page => page.evaluate(() => [...document.querySelectorAll('[data-text]')].flatMap(e => {
  if (!e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return [];
  const r = e.getBoundingClientRect(), text = e.innerText.trim();
  return text && r.width && r.height ? [{ text, x: r.x, y: r.y, w: r.width, h: r.height, font: parseFloat(getComputedStyle(e).fontSize) }] : [];
}));

function run(cmd, args) {
  const r = spawnSync(cmd, args, { encoding: 'utf8' });
  if (r.error) throw new Error(`${cmd}: ${r.error.message}`);
  if (r.status !== 0) throw new Error(`${cmd} failed: ${r.stderr.trim().split('\n').slice(-3).join(' | ')}`);
}

async function shootChunk(page, c, fps, out) {
  const tmp = out + '.part.mp4';
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(fps), '-i', '-', '-c:v', 'libx264',
    '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(fps), tmp], { stdio: ['pipe', 'ignore', 'pipe'] });
  let err = ''; ff.stderr.on('data', d => { err += d; }); ff.stdin.on('error', () => {});
  const done = new Promise((ok, no) => { ff.on('error', no); ff.on('close', code => (code ? no(new Error(`ffmpeg: ${err.trim()}`)) : ok())); });
  done.catch(() => {});
  try {
    for (let k = c.from; k < c.to; k++) {
      if (!ff.stdin.write(await shoot(page, k / fps))) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), done]);
    }
  } finally { ff.stdin.end(); }
  await done;
  fs.renameSync(tmp, out);
}

async function main() {
  const a = parseArgs(process.argv.slice(2)), MODES = ['slides', 'frame', 'strip', 'check', 'video'];
  if (!MODES.includes(a.mode) || !a.page) throw new Error(`usage: render.mjs ${MODES.join('|')} <page.html> [options]; see the top of this file`);
  const file = path.resolve(a.page);
  if (!fs.existsSync(file)) throw new Error(`no such page: ${file}`);
  if (a.mode !== 'check' && !a.out) throw new Error('--out is required');
  const out = a.out && path.resolve(a.out), problems = [], served = {};
  if (out) fs.mkdirSync(a.mode === 'slides' ? out : path.dirname(out), { recursive: true });
  const browser = await loadChromium().launch({ channel: 'chrome', headless: true, args: ['--hide-scrollbars', '--force-color-profile=srgb', '--enable-gpu', '--ignore-gpu-blocklist'] });
  try {
    const { page, film } = await openPage(browser, file, a.w, a.h, problems, served);
    if (a.mode === 'slides') {
      if (!film.slides.length) throw new Error('FILM.slides is empty: list the seconds that work as still slides');
      const rows = [];
      for (const [i, s] of film.slides.entries()) {
        const name = `${String(i + 1).padStart(2, '0')}.jpg`;
        fs.writeFileSync(path.join(out, name), await shoot(page, s.t));
        rows.push({ file: name, id: s.id, t: s.t, texts: await textBoxes(page) });
      }
      fs.writeFileSync(path.join(out, 'slides.json'), JSON.stringify({ size: [a.w, a.h], slides: rows }, null, 2));
      console.log(`${rows.length} slides -> ${out}`);
    } else if (a.mode === 'frame') {
      fs.writeFileSync(out, await shoot(page, +(a.t ?? 0)));
      console.log(out);
    } else if (a.mode === 'strip') {
      const every = +(a.every ?? 1), ts = [];
      if (!(every > 0)) throw new Error('--every must be a positive number of seconds');
      for (let t = 0; t < film.duration - 1e-6; t += every) ts.push(+t.toFixed(3));
      const shots = [];
      for (const t of ts) shots.push({ t, src: `data:image/jpeg;base64,${(await shoot(page, t, { type: 'jpeg', quality: 80 })).toString('base64')}` });
      const cols = Math.min(6, shots.length), tw = 240, sheet = await browser.newPage({ viewport: { width: cols * tw, height: 400 } });
      await sheet.setContent(`<style>body{margin:0;background:#111;display:grid;grid-template-columns:repeat(${cols},${tw}px);font:14px sans-serif;color:#eee}img{width:${tw}px;display:block}p{margin:3px 6px 8px}</style>`
        + shots.map(s => `<div><img src="${s.src}"><p>${s.t.toFixed(1)} s</p></div>`).join(''));
      await sheet.screenshot({ path: out, fullPage: true, type: 'jpeg', quality: 88 });
      console.log(`${shots.length} frames -> ${out}`);
    } else if (a.mode === 'check') {
      const ts = [0.13, 0.37, 0.62, 0.88].map(x => +(x * film.duration).toFixed(3)), sha = b => crypto.createHash('sha256').update(b).digest('hex');
      const first = []; for (const t of ts) first.push(sha(await shoot(page, t, { type: 'png' })));
      const again = await openPage(browser, file, a.w, a.h, problems), bad = [];
      for (const i of [3, 1, 2, 0]) if (sha(await shoot(again.page, ts[i], { type: 'png' })) !== first[i]) bad.push(ts[i]);
      if (bad.length) throw new Error(`second ${bad.join(', ')} looks different when shot again: render(t) depends on something other than t`);
      console.log('same second, same pixels');
    } else {
      const fps = +(a.fps ?? 30), workers = Math.max(1, +(a.workers ?? 3)), dir = `${out}.chunks`, stamp = path.join(dir, 'source.json');
      fs.mkdirSync(dir, { recursive: true });
      const key = `${file} ${a.w}x${a.h} ${fps} ${film.duration}`, was = fs.existsSync(stamp) ? JSON.parse(fs.readFileSync(stamp, 'utf8')) : { files: {} };
      const nameOf = c => path.join(dir, `${String(c.i).padStart(4, '0')}.mp4`), list = chunks(film.duration, fps);
      if (a.redo && was.key !== key) throw new Error('--redo needs a finished video with the same page, size, fps and duration; run without --redo');
      const todo = pending(list, { fps, sameSource: was.key === key && sameFiles(was.files, served, hashFile), redo: a.redo, exists: c => fs.existsSync(nameOf(c)) });
      for (const c of todo) fs.rmSync(nameOf(c), { force: true });
      const save = () => fs.writeFileSync(stamp, JSON.stringify({ key, files: served }));
      save();
      const pages = [page]; while (pages.length < Math.min(workers, todo.length)) pages.push((await openPage(browser, file, a.w, a.h, problems, served)).page);
      const queue = [...todo], t0 = Date.now(); let n = 0;
      await Promise.all(pages.map(async p => { for (let c; (c = queue.shift());) { await shootChunk(p, c, fps, nameOf(c)); console.error(`chunk ${++n}/${todo.length} (${((Date.now() - t0) / 1000).toFixed(0)} s)`); } }));
      save();
      fs.writeFileSync(path.join(dir, 'list.txt'), list.map(c => `file '${path.basename(nameOf(c))}'`).join('\n'));
      run('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-i', path.join(dir, 'list.txt'), '-c', 'copy', '-movflags', '+faststart', out]);
      console.log(`${film.duration} s at ${fps} fps, ${todo.length}/${list.length} chunks shot -> ${out}`);
    }
  } finally { await browser.close(); }
  if (problems.length) throw new Error([...new Set(problems)].join('\n  '));
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  main().catch(e => { console.error(`FAIL ${e.message}`); process.exit(1); });
}
