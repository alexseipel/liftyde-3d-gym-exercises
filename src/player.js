// Plays an exercise on a canvas: runs the clock, follows the canvas's size and lets people turn the figure.
//
//   const player = await Player.create(document.querySelector('canvas'), { data: 'data/', exercise: 'barbell-squat' });
//   player.look = 'outline'; player.speed = 0.35; player.pause(); player.seek(0.5);

import { Figure, LOOKS, PEOPLE } from './figure.js';
import { repAt } from './motion.js';

export { Figure, LOOKS, PEOPLE, repAt };

export class Player {
  /**
   * data: address of the data folder · exercise: what to show first · person: 'man' or 'woman' · autoplay: by default yes, unless the visitor asked for less motion
   * look, dark, ground, accent, body, zoom, tide: see Figure.draw · onframe({ u, rep, exercise }): called after every picture
   */
  static async create(canvas, { data = 'data/', exercise, person = 'man', autoplay = !matchMedia('(prefers-reduced-motion: reduce)').matches, onframe, ...options } = {}) {
    const p = new Player();
    Object.assign(p, { canvas, onframe, figure: await Figure.create(canvas, data, exercise, person), playing: autoplay, seconds: 0, clock: 0, exercise: null });
    p.#options = { look: 'mirror', dark: false, ground: undefined, accent: undefined, body: undefined, zoom: 1, tide: 0.5, azimuth: 0, elevation: 0, speed: 1, ...options };
    if (exercise) await p.show(exercise);
    p.#listen();
    return p;
  }

  #options; #dirty = true; #visible = true; #frame = 0; #last = 0; #stop = new AbortController(); #watchers = [];

  /** Every exercise by its id, with name, equipment and muscles. */
  get exercises() { return this.figure.index.exercises; }

  async show(id) {
    const exercise = await this.figure.load(id);
    if (this.figure.wanted !== id) return;                             // somebody has picked another one in the meantime
    this.exercise = { id, ...exercise };
    this.seconds = 0; this.azimuth = 0; this.elevation = 0;
  }

  /** Who does the exercises, 'man' or 'woman'. */
  get person() { return this.figure.person; }
  async setPerson(person) { await this.figure.setPerson(person); this.#dirty = true; }

  play() { this.playing = true; }
  pause() { this.playing = false; }
  /** Goes to a moment of the current rep, 0 to 1. */
  seek(u) {
    u = Math.min(0.9999, Math.max(0, u));
    for (let i = 0; i < 6; i++) this.seconds += (u - repAt(this.seconds, this.exercise.seconds).u) * this.exercise.seconds;    // reps differ in length, so come closer step by step
    this.#dirty = true;
  }
  get position() { return repAt(this.seconds, this.exercise.seconds); }

  /** Draws the current moment now. Not needed as long as the player runs by itself. */
  draw() {
    if (!this.exercise) return;
    const { canvas } = this, box = canvas.getBoundingClientRect(), density = Math.min(2, devicePixelRatio || 1);
    const w = Math.round(box.width * density), h = Math.round(box.height * density);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    this.figure.draw({ ...this.#options, u: this.position.u, time: this.clock });
    this.onframe?.({ ...this.position, exercise: this.exercise });
  }

  destroy() { cancelAnimationFrame(this.#frame); this.#stop.abort(); this.#watchers.forEach((w) => w.disconnect()); this.figure.gl.getExtension('WEBGL_lose_context')?.loseContext(); }

  #listen() {
    const { canvas } = this, on = (type, f) => canvas.addEventListener(type, f, { signal: this.#stop.signal });
    let grip = null;
    on('pointerdown', (e) => { grip = [e.clientX, e.clientY, this.azimuth, this.elevation]; canvas.setPointerCapture(e.pointerId); });
    on('pointermove', (e) => { if (grip) { this.azimuth = grip[2] - (e.clientX - grip[0]) * 0.55; this.elevation = Math.max(-14, Math.min(40, grip[3] + (e.clientY - grip[1]) * 0.3)); } });
    for (const type of ['pointerup', 'pointercancel']) on(type, () => { grip = null; });
    on('keydown', (e) => { const step = { ArrowLeft: 12, ArrowRight: -12 }[e.key]; if (step) { this.azimuth += step; e.preventDefault(); } });
    if (!canvas.style.touchAction) canvas.style.touchAction = 'pan-y';  // a finger moving sideways turns, up and down scrolls the page
    const size = new ResizeObserver(() => { this.#dirty = true; }), sight = new IntersectionObserver(([e]) => { this.#visible = e.isIntersecting; this.#dirty = true; });
    size.observe(canvas); sight.observe(canvas); this.#watchers = [size, sight];
    const tick = (now) => {
      this.#frame = requestAnimationFrame(tick);
      const passed = Math.min(0.1, (now - this.#last) / 1000); this.#last = now;
      if (!this.#visible) return;                                       // costs nothing while it is scrolled away
      if (this.playing) { this.seconds += passed * this.speed; this.clock += passed * this.speed; } else if (!this.#dirty) return;
      this.#dirty = false; this.draw();
    };
    this.#frame = requestAnimationFrame(tick);
  }

  // look, dark, ground, accent, body, zoom, tide, azimuth, elevation and speed can be read and set at any time.
  static {
    for (const name of ['look', 'dark', 'ground', 'accent', 'body', 'zoom', 'tide', 'azimuth', 'elevation', 'speed']) {
      Object.defineProperty(Player.prototype, name, { get() { return this.#options[name]; }, set(value) { this.#options[name] = value; this.#dirty = true; } });
    }
  }
}
