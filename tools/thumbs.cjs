// The small pictures of the demo page, with a transparent ground. Needs Playwright with Chromium: npm install --no-save playwright && npx playwright install chromium
//   node tools/thumbs.cjs burpee sit-up      these two
//   node tools/thumbs.cjs                    all that are missing
const { chromium } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');

const root = path.resolve(__dirname, '..'), folder = path.join(root, 'demo/thumbs');
const TYPE = { '.js': 'text/javascript', '.json': 'application/json' };

/** Runs in the page: { id: picture as base64 }. */
async function draw(ids) {
  const { Figure } = await import('/src/figure.js');
  const S = 832, N = 208, out = {};
  const big = Object.assign(document.createElement('canvas'), { width: S, height: S }), figure = await Figure.create(big, '/data/');
  const small = () => Object.assign(document.createElement('canvas'), { width: N, height: N }).getContext('2d', { willReadFrequently: true });
  const shot = (u, ground) => {
    figure.draw({ u, ground, look: 'outline', zoom: 1.12 });
    const g = small();
    g.imageSmoothingQuality = 'high';
    g.drawImage(big, 0, 0, N, N);
    return g.getImageData(0, 0, N, N);
  };
  for (const id of ids) {
    const e = await figure.load(id), far = /deadlift/.test(id) ? 0.3 : 0.72, u = e.progress.findIndex((p) => p > far) / figure.index.moments;
    // The same picture on black and on white tells how opaque each pixel is.
    const a = shot(u, '#000000'), b = shot(u, '#ffffff');
    for (let i = 0; i < a.data.length; i += 4) {
      const opaque = 255 - (b.data[i + 1] - a.data[i + 1]);
      for (let c = 0; c < 3; c++) a.data[i + c] = opaque ? Math.min(255, a.data[i + c] * 255 / opaque) : 0;
      a.data[i + 3] = opaque;
    }
    const g = small();
    g.putImageData(a, 0, 0);
    out[id] = g.canvas.toDataURL('image/webp', 0.86).split(',')[1];
  }
  return out;
}

(async () => {
  const known = Object.keys(JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'))).exercises);
  const ids = process.argv.length > 2 ? process.argv.slice(2) : known.filter((id) => !fs.existsSync(path.join(folder, `${id}.webp`)));
  const wrong = ids.filter((id) => !known.includes(id));
  if (wrong.length) throw new Error(`Not in data/index.json: ${wrong.join(', ')}`);
  const server = http.createServer((request, response) => fs.readFile(path.join(root, request.url), (error, data) => {
    response.writeHead(error ? 404 : 200, { 'content-type': TYPE[path.extname(request.url)] ?? 'application/octet-stream' });
    response.end(error ? '' : data);
  })).listen(0, '127.0.0.1');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/package.json`);
  for (const [id, data] of Object.entries(await page.evaluate(draw, ids))) {
    fs.writeFileSync(path.join(folder, `${id}.webp`), Buffer.from(data, 'base64'));
    console.log(id);
  }
  await browser.close();
  server.close();
})();
