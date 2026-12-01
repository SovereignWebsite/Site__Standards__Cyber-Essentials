// render_film.js: deterministic MP4 render of a film version.
// Usage: node tools/render_film.js <base-url> <film-dir> <out.mp4> [fps]
// Needs the site served at base-url, Playwright and ffmpeg.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
(async () => {
  const [base, dir, out, fpsArg] = process.argv.slice(2); const fps = +(fpsArg || 15);
  const scenes = JSON.parse(fs.readFileSync(path.join(dir, 'scenes.json')));
  const total = scenes.scenes.reduce((a, s) => a + s.seconds, 0);
  const frames = fs.mkdtempSync('/tmp/claude-0/-home-user-SGit-AI--Website--Standards/f7048747-f34e-5b57-b2c2-7c7e20fefba5/scratchpad/frames-');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto(base + '/studio/');
  await p.waitForFunction(() => window.StudioFilm);
  await p.evaluate(async (u) => { const f = await (await fetch(u)).json(); const c = document.createElement('canvas'); window.__f = new StudioFilm(c, f, '', null); window.__c = c; }, base + '/studio/films/' + scenes.id + '/' + scenes.version + '/scenes.json');
  const n = Math.ceil(total * fps);
  for (let i = 0; i < n; i++) {
    const data = await p.evaluate((t) => { window.__f.at(t); return window.__c.toDataURL('image/jpeg', 0.9).split(',')[1]; }, i / fps);
    fs.writeFileSync(path.join(frames, String(i).padStart(5, '0') + '.jpg'), Buffer.from(data, 'base64'));
  }
  await b.close();
  // audio: each scene's file delayed to its start + lead
  const args = ['-y', '-framerate', String(fps), '-i', path.join(frames, '%05d.jpg')]; let acc = 0; const parts = [];
  scenes.scenes.forEach((s, i) => { if (s.audio) { args.push('-i', path.join(dir, s.audio)); const ms = Math.round((acc + (s.lead || 0)) * 1000); parts.push(`[${parts.length + 1}:a]adelay=${ms}|${ms}[a${parts.length}]`); } acc += s.seconds; });
  const mix = parts.join(';') + ';' + parts.map((_, i) => `[a${i}]`).join('') + `amix=inputs=${parts.length}:normalize=0[aout]`;
  args.push('-filter_complex', mix, '-map', '0:v', '-map', '[aout]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '28', '-c:a', 'aac', '-b:a', '96k', '-t', String(total), '-movflags', '+faststart', out);
  execFileSync('ffmpeg', args, { stdio: 'ignore' });
  fs.rmSync(frames, { recursive: true });
  console.log('wrote', out, n, 'frames', total, 's');
})();
