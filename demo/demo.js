import { Player } from '../src/player.js';

const $ = (id) => document.getElementById(id);
const stage = $('stage'), canvas = $('canvas');
const GROUNDS = { blue: ['#2536e0', 'Blue', false], light: ['#f2f1ec', 'Light', false], dark: ['#0b0c19', 'Dark', true] };
const LOOKS = { mirror: 'Mirror', outline: 'Outline', contour: 'Contour' };
const AREAS = {
  All: null, Chest: ['chest'], Back: ['lats', 'upper back', 'lower back', 'traps'], Shoulders: ['front delts', 'side delts', 'rear delts'], Arms: ['biceps', 'triceps', 'forearms'],
  Legs: ['quads', 'hamstrings', 'glutes', 'calves', 'outer hips', 'inner thighs'], Core: ['abs', 'obliques'],
};
const ICONS = { pause: '<svg viewBox="0 0 20 20"><path d="M4 2h4v16H4zM12 2h4v16h-4z"/></svg>', play: '<svg viewBox="0 0 20 20"><path d="M4 1.5 18 10 4 18.5z"/></svg>' };
const element = (tag, text, name) => { const e = document.createElement(tag); if (text) e.textContent = text; if (name) e.className = name; return e; };
const press = (box, value) => { for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.value === value); };

let player;
try {
  const { exercises } = await (await fetch('data/index.json')).json(), wish = location.hash.slice(1), first = exercises[wish] ? wish : 'barbell-squat';
  buildStrip(exercises);
  buildControls();
  describe(first, exercises[first], 'auto');
  player = await Player.create(canvas, { exercise: first, ground: GROUNDS.blue[0], onframe: ({ u }) => { if (document.activeElement !== $('seek') || player?.playing) $('seek').value = u; } });
  start();
  canvas.classList.add('ready');
  $('hint').textContent = 'Drag the figure to turn it';
  setTimeout(() => $('poster').remove(), 400);
} catch (error) {
  console.error(error);
  $('hint').textContent = 'The figure could not be drawn. It needs a browser with WebGL2.';
}

function buildStrip(exercises) {
  // Only the pictures in or near view are loaded. Browsers do not all manage this by themselves in a row that scrolls sideways.
  const near = new IntersectionObserver((seen) => { for (const { isIntersecting, target } of seen) if (isIntersecting) { target.src = `demo/thumbs/${target.dataset.id}.webp`; near.unobserve(target); } }, { root: $('strip'), rootMargin: '0px 600px' });
  for (const [id, e] of Object.entries(exercises)) {
    const b = element('button'), img = element('img');
    b.dataset.value = id; b.title = e.name; img.dataset.id = id; img.alt = `${e.name}, ${e.equipment.toLowerCase()}`; img.width = img.height = 104;
    b.append(img); b.onclick = () => choose(id); b.onpointerenter = () => player?.figure.prepare(id).catch(() => {}); $('strip').append(b); near.observe(img);
  }
  for (const area of Object.keys(AREAS)) { const b = element('button', area); b.dataset.value = area; b.onclick = () => showArea(area, exercises); $('areas').append(b); }
  press($('areas'), 'All');
}

/** Only the exercises whose first working muscle belongs to this part of the body. */
function showArea(area, exercises) {
  press($('areas'), area);
  for (const b of $('strip').children) b.hidden = AREAS[area] !== null && !AREAS[area].includes(exercises[b.dataset.value].working[0]);
  $('strip').scrollLeft = 0;
}

function describe(id, e, behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth') {
  $('name').textContent = e.name; $('equipment').textContent = e.equipment;
  $('muscles').replaceChildren(...e.working.map((m) => element('li', m)), ...e.helping.map((m) => element('li', m, 'helps')));
  press($('strip'), id);
  const b = $('strip').querySelector('[aria-pressed=true]');
  if (b.hidden) showArea('All', player.exercises);
  $('strip').scrollTo({ left: b.offsetLeft - ($('strip').clientWidth - b.clientWidth) / 2, behavior });
}

async function choose(id) {
  describe(id, player?.exercises[id]);
  try { await player.show(id); player.draw(); history.replaceState(null, '', '#' + id); } catch (error) { console.error(error); $('name').textContent = 'Could not be loaded'; }
}

function setPlaying(on) {
  if (on) player.play(); else player.pause();
  $('play').innerHTML = on ? ICONS.pause : ICONS.play; $('play').setAttribute('aria-label', on ? 'Pause' : 'Play');
}

function setGround(name) {
  if (!player) return;
  const [color, , dark] = GROUNDS[name];
  stage.dataset.ground = name; press($('grounds'), name); player.ground = color; player.dark = dark;
  if (name === 'blue' && player.look === 'contour') setLook('mirror');
}

function setLook(name) {
  if (!player) return;
  player.look = name; press($('looks'), name);
  if (name === 'contour' && stage.dataset.ground === 'blue') setGround('dark');           // blue lines need another ground
}

function buildControls() {
  for (const [value, label] of Object.entries(LOOKS)) { const b = element('button', label); b.dataset.value = value; b.onclick = () => setLook(value); $('looks').append(b); }
  for (const [value, [color, label]] of Object.entries(GROUNDS)) { const b = element('button'); b.dataset.value = value; b.style.setProperty('--swatch', color); b.setAttribute('aria-label', label); b.onclick = () => setGround(value); $('grounds').append(b); }
  press($('looks'), 'mirror'); press($('grounds'), 'blue'); $('play').innerHTML = ICONS.pause;
}

function start() {
  setLook('mirror'); setGround('blue'); setPlaying(player.playing);
  $('play').onclick = () => setPlaying(!player.playing);
  $('slow').onclick = () => { const slow = player.speed === 1; player.speed = slow ? 0.35 : 1; $('slow').setAttribute('aria-pressed', slow); };
  $('seek').oninput = (e) => { setPlaying(false); player.seek(+e.target.value); };
  addEventListener('hashchange', () => { const id = location.hash.slice(1); if (player.exercises[id] && id !== player.exercise.id) choose(id); });
}

$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText($('snippet').textContent); $('copy').textContent = 'Copied'; } catch { $('copy').textContent = 'Select the text to copy it'; }
  setTimeout(() => { $('copy').textContent = 'Copy'; }, 2000);
};
