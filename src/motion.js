// A whole repetition as a closed, smooth curve. Moments go in, turns and shifts of the joints come out. No drawing.

/** Which rep it is after `t` seconds and how far through it (0 to 1). Nobody keeps time like a clock: reps differ by up to a sixteenth. */
export function repAt(t, seconds) {
  const x = t / seconds;
  const w = x + 0.019 * (Math.sin(1.82 * x + 1) - Math.sin(1)) + 0.009 * Math.sin(2.95 * x);
  const rep = Math.floor(w);
  return { rep, u: w - rep };
}

/** Neighbours and weights of the Catmull-Rom curve through `count` moments that ends where it starts. */
function spread(u, count) {
  const x = (u - Math.floor(u)) * count, i = Math.floor(x) % count, t = x - Math.floor(x), t2 = t * t, t3 = t2 * t;
  return {
    at: [(i + count - 1) % count, i, (i + 1) % count, (i + 2) % count],
    w: [-0.5 * t + t2 - 0.5 * t3, 1 - 2.5 * t2 + 1.5 * t3, 0.5 * t + 2 * t2 - 1.5 * t3, -0.5 * t2 + 0.5 * t3],
  };
}

/** `read(name, scale)` returns one array of the exercise's file as real numbers, or null. */
export function createMotion(exercise, moments, read) {
  const rotation = read('rotation', 1), translation = read('translation', 3), stretch = read('stretch', 3);
  const { joints, cables } = exercise, firstCable = joints - cables;
  const curve = (list) => (u) => {
    const { at, w } = spread(u, moments);
    return Math.min(1, Math.max(0, w[0] * list[at[0]] + w[1] * list[at[1]] + w[2] * list[at[2]] + w[3] * list[at[3]]));
  };
  return {
    progress: curve(exercise.progress), // how far along the movement: 0 at the start, 1 at the far end
    breath: curve(exercise.breath),     // how full the lungs are
    effort: curve(exercise.effort),     // how hard the working muscles pull

    /** Fills `out` with eight numbers per joint: turn (w x y z), shift (x y z), length (1, except for cables). */
    pose(u, out) {
      const { at, w } = spread(u, moments);
      const mix = (a, width, c) => w[0] * a[at[0] * width + c] + w[1] * a[at[1] * width + c] + w[2] * a[at[2] * width + c] + w[3] * a[at[3] * width + c];
      for (let j = 0; j < joints; j++) {
        const o = j * 8;
        let length = 0;
        for (let c = 0; c < 4; c++) { out[o + c] = mix(rotation, joints * 4, j * 4 + c); length += out[o + c] ** 2; }
        length = Math.sqrt(length);
        for (let c = 0; c < 4; c++) out[o + c] /= length;
        for (let c = 0; c < 3; c++) out[o + 4 + c] = mix(translation, joints * 3, j * 3 + c);
        out[o + 7] = j >= firstCable && stretch ? mix(stretch, cables, j - firstCable) : 1;
      }
      return out;
    },
  };
}
