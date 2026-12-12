// Render the Yakai scene to a seamless loop: node src/yakai_video.js <frames_dir>
// Frames 0..(L+X)*FPS are drawn with a hand-stepped clock; ffmpeg folds the tail into the head.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [L, X, FPS] = [132, 4, 30];
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = fs.readFileSync(path.join(__dirname, '..', 'app', 'yakai.html'), 'utf8');
  await p.addInitScript(() => { window.__T = 0; });
  await p.setContent('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0}[hidden]{display:none!important}</style></head><body>' +
    page.replace("let S = {...DEF};", "let S = {...DEF, breath: 'on'};"));
  await p.waitForTimeout(500);
  const total = (L + X) * FPS;
  for (let i = 0; i < total; i++) {
    const url = await p.evaluate(t => { window.__T = t; window.__draw(0); return document.getElementById('scene').toDataURL('image/jpeg', 0.95); }, i / FPS);
    fs.writeFileSync(path.join(out, String(i).padStart(5, '0') + '.jpg'), Buffer.from(url.split(',')[1], 'base64'));
    if (i % 600 === 0) console.log('frame', i, '/', total);
  }
  await b.close();
})();
