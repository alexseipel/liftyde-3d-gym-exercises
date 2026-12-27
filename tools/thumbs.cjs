// The small pictures of the demo page, with a transparent ground. Needs Playwright with Chromium: npm install --no-save playwright && npx playwright install chromium
//   node tools/thumbs.cjs burpee sit-up      these two, with the man and with the woman
//   node tools/thumbs.cjs                    all that are missing
//   node tools/thumbs.cjs --poster           demo/poster.webp, which stands in for the figure while the page loads
const { chromium } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');

const root = path.resolve(__dirname, '..'), folder = path.join(root, 'demo/thumbs');
const TYPE = { '.js': 'text/javascript', '.json': 'application/json' };

/** Runs in the page: { id: picture as base64 }. */
async function draw({ ids, person, width, height, scale, options }) {
  const { Figure } = await import('/src/figure.js');
  const out = {}, big = Object.assign(document.createElement('canvas'), { width: width * scale, height: height * scale }), figure = await Figure.create(big, '/data/', undefined, person);
  const small = () => Object.assign(document.createElement('canvas'), { width, height }).getContext('2d', { willReadFrequently: true });
  const shot = (u, ground) => {
    figure.draw({ u, ground, ...options });
    const g = small();
    g.imageSmoothingQuality = 'high';
    g.drawImage(big, 0, 0, width, height);
    return g.getImageData(0, 0, width, height);
  };
  for (const id of ids) {
    const e = await figure.load(id), far = /deadlift/.test(id) ? 0.3 : 0.72, u = options.u ?? e.progress.findIndex((p) => p > far) / figure.index.moments;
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

const THUMB = { width: 208, height: 208, scale: 4, options: { look: 'outline', zoom: 1.12 } };
const POSTER = { width: 960, height: 1200, scale: 2, options: { look: 'mirror', u: 0 } };                // 4 to 5, the shape in which the camera sees the most

(async () => {
  const known = Object.keys(JSON.parse(fs.readFileSync(path.join(root, 'data/index.json'))).exercises);
  const poster = process.argv[2] === '--poster';
  const wanted = poster ? ['barbell-squat'] : process.argv.slice(2), wrong = wanted.filter((id) => !known.includes(id));
  if (wrong.length) throw new Error(`Not in data/index.json: ${wrong.join(', ')}`);
  const server = http.createServer((request, response) => fs.readFile(path.join(root, request.url), (error, data) => {
    response.writeHead(error ? 404 : 200, { 'content-type': TYPE[path.extname(request.url)] ?? 'application/octet-stream' });
    response.end(error ? '' : data);
  })).listen(0, '127.0.0.1');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/package.json`);
  for (const person of poster ? ['man'] : ['man', 'woman']) {
    const file = (id) => (poster ? path.join(root, 'demo/poster.webp') : path.join(folder, person === 'man' ? '' : person, `${id}.webp`));
    const ids = wanted.length ? wanted : known.filter((id) => !fs.existsSync(file(id)));
    for (const [id, data] of Object.entries(await page.evaluate(draw, { ids, person, ...(poster ? POSTER : THUMB) }))) {
      fs.mkdirSync(path.dirname(file(id)), { recursive: true });
      fs.writeFileSync(file(id), Buffer.from(data, 'base64'));
      console.log(person, id);
    }
  }
  await browser.close();
  server.close();
})();
