// Draws the figure with WebGL2 and nothing else. It keeps no clock: you say which moment of the rep you want to see.
//
//   const figure = await Figure.create(canvas, 'data/');
//   await figure.load('barbell-squat');
//   figure.draw({ u: 0.4, look: 'mirror', dark: false });

import { createMotion } from './motion.js';
import { BODY_VERTEX, BODY_FRAGMENT, GEAR_VERTEX, GEAR_FRAGMENT, HULL_FRAGMENT, SCREEN_VERTEX, FLOOR_FRAGMENT } from './shaders.js';

export const LOOKS = ['mirror', 'outline', 'contour'];
export const PEOPLE = { man: { entry: 'figure', file: 'figure.bin.gz' }, woman: { entry: 'woman', file: 'figure-woman.bin.gz' } };  // entry in index.json, and the file, so that it need not wait for the index
const GROUND = { light: '#f5f1e9', dark: '#0d0f15' };
const MATERIALS = { // colour in the light and in the dark room, and how far light may change it
  steel: [[0.56, 0.57, 0.63], [0.60, 0.615, 0.68], 0.45], rubber: [[0.086, 0.086, 0.114], [0.17, 0.175, 0.23], 0.45],
  pad: [[0.20, 0.205, 0.265], [0.235, 0.245, 0.325], 0.4], frame: [[0.45, 0.46, 0.53], [0.33, 0.345, 0.43], 0.35],
  accent: [[0.56, 0.57, 0.63], [0.60, 0.615, 0.68], 0.22], cable: [[0.2, 0.2, 0.28], [0.60, 0.615, 0.70], 0.1],
  shoe: [[0.086, 0.086, 0.114], [0.17, 0.175, 0.23], 0.4],
};

const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map((x) => x / l); };
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
async function get(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r;
}
/** The files with numbers are packed with gzip. Some servers unpack them on the way. */
async function getNumbers(url) {
  const file = await (await get(url)).arrayBuffer(), [a, b] = new Uint8Array(file, 0, 2);
  return a === 0x1f && b === 0x8b ? new Response(new Blob([file]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : file;
}

export class Figure {
  /**
   * `data` is the address of the data folder, with a slash at the end. `first`, if you know it already, is loaded at the same time as the body.
   * `person`: who does the exercises, 'man' or 'woman'
   */
  static async create(canvas, data, first, person = 'man') {
    const gl = canvas.getContext('webgl2', { antialias: true, alpha: false });
    if (!gl) throw new Error('This browser has no WebGL2.');
    const f = new Figure();
    Object.assign(f, { gl, canvas, data, loaded: new Map(), current: null, bodies: new Map(), joints: new Float32Array(128 * 4), nothing: gl.createVertexArray() });
    f.#compile();                                                      // the graphics card can do this while the files are on their way
    f.ready = get(data + 'index.json').then((r) => r.json()).then((i) => { f.index = i; });
    await Promise.all([f.setPerson(person), f.ready.then(() => first && f.load(first))]);
    for (const p of Object.values(f.programs)) f.#finish(p);
    return f;
  }

  /** Loads an exercise, unless it is there already, and makes it the one that is drawn. */
  async load(id) {
    this.wanted = id;
    const ready = await this.prepare(id);
    if (this.wanted === id) this.current = ready;                     // a later call wins, whatever arrives first
    return ready.exercise;
  }

  /** Loads an exercise ahead of time, for example when the pointer comes near its button. */
  async prepare(id) {
    const exercise = this.index.exercises[id];
    if (!exercise) throw new Error(`Unknown exercise: ${id}`);
    if (!this.loaded.has(id)) this.loaded.set(id, getNumbers(this.data + exercise.file).then((file) => this.#unpack(exercise, file)));
    try { return await this.loaded.get(id); } catch (error) { this.loaded.delete(id); throw error; }
  }

  /** Changes who does the exercises: 'man' or 'woman'. Loads the body, unless it is there already. All exercises fit both. */
  async setPerson(person) {
    this.wantedPerson = person;
    const body = await this.preparePerson(person);
    if (this.wantedPerson === person) Object.assign(this, { person, body });
  }

  /** Loads a body ahead of time. */
  async preparePerson(person) {
    if (!Object.hasOwn(PEOPLE, person)) throw new Error(`Unknown person: ${person}`);
    if (!this.bodies.has(person)) this.bodies.set(person, Promise.all([getNumbers(this.data + PEOPLE[person].file), this.ready]).then(([file]) => this.#build(file, this.index[PEOPLE[person].entry].arrays)));
    try { return await this.bodies.get(person); } catch (error) { this.bodies.delete(person); throw error; }
  }

  /**
   * Draws one picture.
   * u: moment of the rep, 0 to 1 · look: one of LOOKS · dark: light or dark room · ground: background as '#rrggbb'
   * accent: the working muscles · body: the rest of the skin, both as '#rrggbb'
   * azimuth, elevation: degrees added to the exercise's own camera · zoom: above 1 is closer
   * tide: height of the blue in the contour look, 0 to 1 · time: seconds, moves its rings and waves
   */
  draw({ u = 0, look = 'mirror', dark = false, ground = dark ? GROUND.dark : GROUND.light, accent = '#ff653f', body = '#ffffff', azimuth = 0, elevation = 0, zoom = 1, tide = 0.5, time = 0 } = {}) {
    const { gl, canvas, current, programs: P } = this, w = canvas.width, h = canvas.height;
    if (!current || !w || !h) return;
    const { exercise: e, motion } = current;
    motion.pose(u, this.joints);
    const view = this.#camera(e.camera, w / h, { azimuth, elevation, zoom, room: look === 'mirror' ? 0.12 : 0 });
    this.dark = dark ? 1 : 0;
    const bits = (names) => names.reduce((a, n) => a | (1 << this.index.muscles.indexOf(n)), 0) >>> 0;
    this.common = {
      ...view, uJoints: this.joints, uDark: this.dark, uLook: LOOKS.indexOf(look), uGround: rgb(ground), uAccent: rgb(accent), uBody: rgb(body), uTime: time, uHeight: h, uTide: tide * 1.8, uMirrored: 0, uHull: 0,
      uSpacing: Math.max(0.015, 13 / h), uFeet: e.feet.flatMap(([x, y]) => [x, y - 0.07]), uWorking: bits(e.working), uHelping: bits(e.helping),
      uLife: [motion.breath(u) * e.breathDepth, motion.effort(u)],
    };
    gl.viewport(0, 0, w, h);
    gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE);
    this.#use(P.floor); gl.bindVertexArray(this.nothing); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST); gl.clear(gl.DEPTH_BUFFER_BIT);
    if (look === 'mirror') {
      this.common.uMirrored = 1;
      this.#scene(P.gear, P.body);
      this.common.uMirrored = 0; gl.clear(gl.DEPTH_BUFFER_BIT);
    }
    if (look !== 'contour') {
      this.common.uHull = (look === 'outline' ? 3.1 : 2.2) * view.uTan * view.distance / h;
      gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT);
      this.#scene(P.gearHull, P.bodyHull);
      gl.disable(gl.CULL_FACE); this.common.uHull = 0;
    }
    this.#scene(P.gear, P.body);
  }

  #scene(gear, body) {
    const { gl, current: { exercise, equipment }, body: { arrays, skin, shoes } } = this;
    this.#use(gear); this.#set('uScale', 3);
    gl.bindVertexArray(equipment); gl.vertexAttribI4ui(2, 0, 0, 0, 0);
    for (const part of exercise.parts) { this.#material(part.material); this.#set('uJoint', part.joint); gl.drawElements(gl.TRIANGLES, part.count, gl.UNSIGNED_SHORT, part.first * 2); }
    gl.bindVertexArray(shoes); this.#material('shoe'); this.#set('uScale', 2); this.#set('uJoint', -2);
    gl.drawElements(gl.TRIANGLES, arrays.shoeIndex[1], gl.UNSIGNED_SHORT, 0);
    this.#use(body); gl.bindVertexArray(skin);
    gl.drawElements(gl.TRIANGLES, arrays.index[1], gl.UNSIGNED_SHORT, 0);
  }

  #material(name) { const [light, dark, shine] = MATERIALS[name]; this.#set('uColor', light.map((x, i) => x + (dark[i] - x) * this.dark)); this.#set('uShine', shine); }

  #camera(c, aspect, { azimuth, elevation, zoom, room }) {
    const a = (c.azimuth + azimuth) * Math.PI / 180, b = Math.max(2, Math.min(60, c.elevation + elevation)) * Math.PI / 180;
    const back = [Math.sin(a) * Math.cos(b), -Math.cos(a) * Math.cos(b), Math.sin(b)], distance = c.distance * 1.06 / zoom;
    const eye = c.target.map((x, i) => x + back[i] * distance - (i === 2 ? room : 0));               // lower, so the mirror image fits in
    const forward = back.map((x) => -x), right = unit(cross(forward, [0, 0, 1])), up = cross(right, forward);
    const tan = Math.max(12 / c.lens, 12 / c.lens * 0.8 / aspect), near = 1, far = 40, A = (far + near) / (near - far), B = 2 * far * near / (near - far);
    const row = (v, s) => [...v, -(v[0] * eye[0] + v[1] * eye[1] + v[2] * eye[2])].map((x) => x * s);
    const X = row(right, 1 / (tan * aspect)), Y = row(up, 1 / tan), Z = row(forward, -1);
    return { distance, uView: [0, 1, 2, 3].flatMap((i) => [X[i], Y[i], A * Z[i] + (i === 3 ? B : 0), -Z[i]]), uEye: eye, uRight: right, uUp: up, uForward: forward, uTan: tan, uAspect: aspect };
  }

  // --- setting up ------------------------------------------------------------------------------------------------

  #compile() {
    this.programs = {
      floor: this.#program(SCREEN_VERTEX, FLOOR_FRAGMENT), body: this.#program(BODY_VERTEX, BODY_FRAGMENT), gear: this.#program(GEAR_VERTEX, GEAR_FRAGMENT),
      bodyHull: this.#program(BODY_VERTEX, HULL_FRAGMENT), gearHull: this.#program(GEAR_VERTEX, HULL_FRAGMENT),
    };
  }

  #build(file, arrays) {
    const { gl } = this;
    const skin = this.#mesh(file, arrays, 'index', [['position', 3, gl.SHORT], ['normal', 4, gl.BYTE], ['joint', 4, gl.UNSIGNED_BYTE, true], ['weight', 4, gl.UNSIGNED_BYTE], ['muscle', 1, gl.UNSIGNED_BYTE, true], ['edge', 1, gl.BYTE]]);
    const shoes = this.#mesh(file, arrays, 'shoeIndex', [['shoePosition', 3, gl.SHORT], ['shoeNormal', 4, gl.BYTE], ['shoeJoint', 1, gl.UNSIGNED_BYTE, true]]);     // and the hair
    return { arrays, skin, shoes };
  }

  #unpack(exercise, file) {
    const { gl } = this, { arrays } = exercise;
    const read = (name, scale) => arrays[name] ? Float32Array.from(new Int16Array(file, ...arrays[name]), (x) => x / 32767 * scale) : null;
    return { exercise, motion: createMotion(exercise, this.index.moments, read), equipment: this.#mesh(file, arrays, 'gearIndex', [['gearPosition', 3, gl.SHORT], ['gearNormal', 4, gl.BYTE]]) };
  }

  /** Attributes get the locations 0, 1, 2 … in the order of the list: [array, numbers per vertex, type, whole numbers?]. */
  #mesh(file, arrays, index, attributes) {
    const { gl } = this, vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, file, gl.STATIC_DRAW);
    attributes.forEach(([name, size, type, whole], i) => {
      gl.enableVertexAttribArray(i);
      if (whole) gl.vertexAttribIPointer(i, size, type, 0, arrays[name][0]); else gl.vertexAttribPointer(i, size, type, true, 0, arrays[name][0]);
    });
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(file, ...arrays[index]), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return vao;
  }

  #program(vertex, fragment) {
    const { gl } = this, program = gl.createProgram();
    const shaders = [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]].map(([type, source]) => {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source); gl.compileShader(shader); gl.attachShader(program, shader);
      return shader;
    });
    gl.linkProgram(program);
    return { program, shaders, uniforms: {} };
  }

  /** Asking how a program turned out makes the browser wait for it, so this comes last. */
  #finish({ program, shaders, uniforms }) {
    const { gl } = this;
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(shaders.map((s) => gl.getShaderInfoLog(s)).join('') || gl.getProgramInfoLog(program) || 'The graphics context was lost.');
    for (let i = 0; i < gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS); i++) {
      const { name, type } = gl.getActiveUniform(program, i);
      uniforms[name.replace('[0]', '')] = { at: gl.getUniformLocation(program, name), type };
    }
  }

  #use(p) { this.gl.useProgram(p.program); this.uniforms = p.uniforms; for (const k in p.uniforms) if (k in this.common) this.#set(k, this.common[k]); }

  #set(name, v) {
    const { gl } = this, u = this.uniforms[name];
    if (!u) return;
    switch (u.type) {
      case gl.FLOAT: gl.uniform1f(u.at, v); break;
      case gl.INT: gl.uniform1i(u.at, v); break;
      case gl.UNSIGNED_INT: gl.uniform1ui(u.at, v); break;
      case gl.FLOAT_VEC2: gl.uniform2fv(u.at, v); break;
      case gl.FLOAT_VEC3: gl.uniform3fv(u.at, v); break;
      case gl.FLOAT_VEC4: gl.uniform4fv(u.at, v); break;
      case gl.FLOAT_MAT4: gl.uniformMatrix4fv(u.at, false, v); break;
    }
  }
}
