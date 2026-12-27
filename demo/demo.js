import { Player, PEOPLE } from '../src/player.js';

const $ = (id) => document.getElementById(id);
const stage = $('stage'), canvas = $('canvas');
const COLOURS = {       // what can be painted, with a few suggestions each. The first one is what you get.
  ground: ['Background', { Blue: '#1d40c8', Light: '#f5f1e9', Dark: '#0d0f15' }],
  accent: ['Working muscles', { Orange: '#ff653f', Yellow: '#ffc21a', Green: '#25c26e', Pink: '#ff4f9a' }],
  body: ['Body', { White: '#ffffff', Sand: '#edbd97', Brown: '#9a6446', Steel: '#a9bbdd' }],
};
let person = 'man';
const picture = (id) => `demo/thumbs/${person === 'man' ? '' : person + '/'}${id}.webp`;
const colours = {}, snippet = $('snippet').textContent;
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
  player = await Player.create(canvas, { exercise: first, ground: COLOURS.ground[1].Blue, onframe: ({ u }) => { if (document.activeElement !== $('seek') || player?.playing) $('seek').value = u; } });
  start();
  canvas.classList.add('ready');
  $('hint').textContent = 'Drag to turn';
  setTimeout(() => $('poster').remove(), 400);
} catch (error) {
  console.error(error);
  $('hint').textContent = 'The figure could not be drawn. It needs a browser with WebGL2.';
}

function buildStrip(exercises) {
  // Only the pictures in or near view are loaded. Browsers do not all manage this by themselves in a row that scrolls sideways.
  const near = new IntersectionObserver((seen) => { for (const { isIntersecting, target } of seen) if (isIntersecting) { target.src = picture(target.dataset.id); near.unobserve(target); } }, { root: $('strip'), rootMargin: '0px 600px' });
  for (const [id, e] of Object.entries(exercises)) {
    const b = element('button'), img = element('img');
    b.dataset.value = id; b.title = e.name; img.dataset.id = id; img.alt = `${e.name}, ${e.equipment.toLowerCase()}`; img.width = img.height = 92;
    b.append(img, element('span', e.name)); b.dataset.words = [e.name, e.equipment, id, ...e.working, ...e.helping].join(' ').toLowerCase().replaceAll('-', ' '); b.onclick = () => choose(id); b.onpointerenter = () => player?.figure.prepare(id).catch(() => {}); $('strip').append(b); near.observe(img);
  }
  for (const area of Object.keys(AREAS)) { const b = element('button', area); b.dataset.value = area; b.onclick = () => { press($('areas'), area); sift(exercises); }; $('areas').append(b); }
  press($('areas'), 'All');
  if (!matchMedia('(max-width: 860px)').matches) $('search').placeholder = `Search ${Object.keys(exercises).length} exercises`;
  $('search').oninput = () => sift(exercises);
  $('search').onkeydown = (e) => { const b = e.key === 'Enter' && $('strip').querySelector('button:not([hidden])'); if (b) { b.click(); $('search').blur(); } };
}

/** Shows the exercises whose first working muscle belongs to the chosen part of the body and that contain every word of the search. */
function sift(exercises) {
  const area = AREAS[$('areas').querySelector('[aria-pressed=true]').dataset.value], words = $('search').value.toLowerCase().replaceAll('-', ' ').split(/\s+/).filter(Boolean);
  let found = 0;
  for (const b of $('strip').children) {
    b.hidden = (area && !area.includes(exercises[b.dataset.value].working[0])) || !words.every((w) => b.dataset.words.includes(w));
    if (!b.hidden) found++;
  }
  $('strip').hidden = !found; $('nothing').hidden = !!found; $('strip').scrollLeft = 0;
}

function describe(id, e, behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth') {
  $('name').textContent = e.name; $('equipment').textContent = e.equipment;
  $('muscles').replaceChildren(...e.working.map((m) => element('li', m)), ...e.helping.map((m) => element('li', m, 'helps')));
  press($('strip'), id);
  const b = $('strip').querySelector('[aria-pressed=true]');
  if (b.hidden) return;
  $('strip').scrollTo({ left: b.offsetLeft - ($('strip').clientWidth - b.clientWidth) / 2, behavior });
}

async function choose(id) {
  describe(id, player?.exercises[id]);
  try { await player.show(id); player.draw(); showSnippet(); history.replaceState(null, '', '#' + id); } catch (error) { console.error(error); $('name').textContent = 'Could not be loaded'; }
}

function setPlaying(on) {
  if (on) player.play(); else player.pause();
  $('play').innerHTML = on ? ICONS.pause : ICONS.play; $('play').setAttribute('aria-label', on ? 'Pause' : 'Play');
}

/** How bright a colour is to the eye, 0 to 1. */
function light(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((x) => (x <= 0.04 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function paint(what, colour) {
  colours[what] = colour; press($(what), colour);
  const own = $(what).querySelector('input'), known = Object.values(COLOURS[what][1]).includes(colour);
  own.setAttribute('aria-pressed', !known); own.style.setProperty('--swatch', colour); own.value = colour;
  if (what === 'accent') stage.style.setProperty('--orange', colour);
  if (what === 'ground') {
    const l = light(colour);
    stage.style.setProperty('--ground', colour); stage.style.setProperty('--on', l < 0.22 ? '#ffffff' : '#141823');
    if (player) player.dark = l < 0.03;
  }
  if (!player) return;
  player[what] = colour;
  if (what === 'ground' && player.look === 'contour' && colour === COLOURS.ground[1].Blue) setLook('mirror');
  showSnippet();
}

/** Man or woman, on the stage and in the small pictures. */
async function setPerson(name) {
  const before = person;
  person = name; press($('people'), name);
  for (const img of $('strip').querySelectorAll('img[src]')) img.src = picture(img.dataset.id);
  if (!player) return;
  showSnippet();
  try { await player.setPerson(name); player.draw(); $('hint').textContent = 'Drag to turn'; } catch (error) { console.error(error); if (before !== name && person === name) await setPerson(before); $('hint').textContent = 'The other figure could not be loaded'; }
}

/** The code to copy shows what is on the stage. */
function showSnippet() {
  const first = (what) => Object.values(COLOURS[what][1])[0], options = [`exercise: '${player.exercise.id}'`];
  if (person !== 'man') options.push(`person: '${person}'`);
  if (player.look !== 'mirror') options.push(`look: '${player.look}'`);
  if (player.dark) options.push('dark: true');
  for (const what of Object.keys(COLOURS)) if (colours[what] && colours[what] !== first(what)) options.push(`${what}: '${colours[what]}'`);
  $('snippet').textContent = snippet.replace("{ exercise: 'barbell-squat' }", options.length > 1 ? `{\n    ${options.join(',\n    ')},\n  }` : `{ ${options[0]} }`);
}

function setLook(name) {
  if (!player) return;
  player.look = name; press($('looks'), name);
  if (name === 'contour' && colours.ground === COLOURS.ground[1].Blue) paint('ground', COLOURS.ground[1].Dark);           // blue lines need another ground
  showSnippet();
}

function buildControls() {
  for (const name of Object.keys(PEOPLE)) { const b = element('button', name[0].toUpperCase() + name.slice(1)); b.dataset.value = name; b.onclick = () => setPerson(name); b.onpointerenter = () => player?.figure.preparePerson(name).catch(() => {}); $('people').append(b); }
  press($('people'), person);
  for (const [value, label] of Object.entries(LOOKS)) { const b = element('button', label); b.dataset.value = value; b.onclick = () => setLook(value); $('looks').append(b); }
  for (const [what, [title, list]] of Object.entries(COLOURS)) {
    const group = element('div', '', 'group'), own = element('input', '', 'swatch');
    group.id = what; group.role = 'group'; group.ariaLabel = title;
    for (const [label, colour] of Object.entries(list)) { const b = element('button', '', 'swatch'); b.dataset.value = colour; b.style.setProperty('--swatch', colour); b.title = b.ariaLabel = label; b.onclick = () => paint(what, colour); group.append(b); }
    own.type = 'color'; own.title = own.ariaLabel = 'Your own colour'; own.oninput = () => paint(what, own.value);
    group.append(own); $('colours').append(element('p', title), group);
    paint(what, Object.values(list)[0]);
  }
  const reset = element('button', 'Reset', 'plain');
  reset.onclick = () => { for (const [what, [, list]] of Object.entries(COLOURS)) paint(what, Object.values(list)[0]); };
  $('colours').append(reset);
  const open = (on) => { $('colours').hidden = !on; $('paint').setAttribute('aria-expanded', on); };
  $('paint').onclick = () => open($('colours').hidden);
  stage.addEventListener('pointerdown', (e) => { if (!$('colours').contains(e.target) && e.target !== $('paint') && e.target !== canvas) open(false); });
  stage.addEventListener('keydown', (e) => { if (e.key === 'Escape') open(false); });
  press($('looks'), 'mirror'); $('play').innerHTML = ICONS.pause;
}

function start() {
  for (const what of Object.keys(COLOURS)) paint(what, colours[what]);      // somebody may have picked one while the figure was loading
  if (person !== 'man') setPerson(person);
  setPlaying(player.playing);
  $('play').onclick = () => setPlaying(!player.playing);
  $('slow').onclick = () => { const slow = player.speed === 1; player.speed = slow ? 0.35 : 1; $('slow').setAttribute('aria-pressed', slow); };
  $('seek').oninput = (e) => { setPlaying(false); player.seek(+e.target.value); };
  addEventListener('hashchange', () => { const id = location.hash.slice(1); if (player.exercises[id] && id !== player.exercise.id) choose(id); });
}

$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText($('snippet').textContent); $('copy').textContent = 'Copied'; } catch { $('copy').textContent = 'Select the text to copy it'; }
  setTimeout(() => { $('copy').textContent = 'Copy'; }, 2000);
};
