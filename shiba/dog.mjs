// The shiba, in parts, so the pictures can move them separately.
// To match a real dog, change the colors here. Everything else follows.
import { Blocks } from './blocks.mjs';

const COAT = { fur: '#ec9440', dark: '#df8330', cream: '#fff4e2', brow: '#ffd3a1', ear: '#ffe3c0', toe: '#c9a27c', ink: '#2a1c1c', tongue: '#f0776b', scarf: '#1f4a86' };
const { fur, dark, cream, brow, ear, toe, ink, tongue, scarf } = COAT;

/** Is p inside a box with rounded corners? c = center, r = half sizes, k = roundness (2 is a ball, 9 is a brick). */
const round = (p, c, r, k) => p.reduce((s, v, i) => s + Math.abs((v - c[i]) / r[i]) ** k, 0) <= 1;
const facing = (color, other) => n => (n[1] < 0 ? color : other); // paint the front only

// Eye shapes as [blocks from the middle, height].
const EYES = {
  open: [[5, 8], [6, 8], [7, 8], [5, 9], [6, 9], [7, 9], [5, 10], [6, 10], [7, 10]],
  half: [[4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [5, 8], [6, 8], [7, 8]],
  shut: [[4, 9], [5, 8], [6, 8], [7, 8], [8, 9]],
  happy: [[4, 8], [5, 9], [6, 10], [7, 9], [8, 8]],
};
EYES.away = EYES.back = EYES.open;
export const NECK = [14, 17, 0];
export const isEye = (x, y, z) => z > 7 && z < 11 && Math.abs(x - 13.5) > 3 && Math.abs(x - 13.5) < 9 && y < 13;

/** eyes is one of the shapes above. */
export function head({ eyes = 'open' } = {}) {
  const m = new Blocks(28, 28, 27);
  const off = x => Math.abs(x - 13.5); // distance from the middle, so both halves match
  m.paint((x, y, z) => {
    const a = off(x), p = [a, y + 0.5, z + 0.5], k = z - 18;
    if (round(p, [0, 17, 9.5], [12, 8.6, 9.2], 4.6)) return fur;
    if (round(p, [8, 14.6, 5], [5.4, 6.6, 4.6], 4)) return fur; // cheeks
    if (round(p, [0, 9, 4.4], [5.4, 7, 3.9], 4)) return cream; // muzzle
    if (z > 7 && z < 15 && a > 3 && a < 8.6 && y > 7 && y < 13) return fur; // flat patches, so the eyes sit straight
    if (k >= 0 && k < 7 && a < 11.6 - k * 0.45 && a > 3.9 + k * 0.85 && y >= 13 && y <= 16.4 - k * 0.2) return fur;
  });
  m.paint((x, y, z, now) => {
    if (!now) return;
    const a = off(x), k = z - 18;
    if (k > 0) return k < 5 && a < 10.3 - k * 0.45 && a > 4.9 + k * 0.85 ? facing(ear, fur) : fur;
    if (z >= 13 && z <= 14 && a > 4.6 && a < 7.6 && y < 13) return brow;
    if (y < 15 && z <= (a < 2 ? 5 : a < 4 ? 6 : 7)) return cream;
    if (z < 2 && y < 20) return cream;
    if (z > 16 || (y < 13 && a < (z < 11 ? 2 : z < 13 ? 3 : z < 15 ? 4 : 8))) return dark; // blaze
  });
  const dab = (x, z, color) => {
    for (let y = 0; y < m.d; y++) { const was = m.get(x, y, z); if (was) return m.set(x, y, z, facing(color, typeof was === 'function' ? fur : was)); }
  };
  for (const x of [12, 13, 14, 15]) for (const z of [6, 7]) for (const y of [1, 2, 3]) if (y > 1 || z === 7 || (x > 12 && x < 15)) m.set(x, y, z, ink); // nose
  for (const [a, z] of [[0, 3], [1, 3], [2, 3], [3, 4]]) for (const x of [13 - a, 14 + a]) dab(x, z, ink); // smile
  for (const x of [13, 14]) for (const z of [1, 2]) dab(x, z, tongue);
  for (const right of [false, true]) {
    for (const [a, z] of EYES[eyes]) dab(right ? 14 + a : 13 - a, z, ink);
    if (eyes === 'open') dab(right ? 14 + 5 : 13 - 7, 10, '#ffffff');
    if (eyes === 'away') for (const z of [8, 9, 10]) dab(right ? 14 + 5 : 13 - 7, z, '#ffffff'); // looking to our right
    if (eyes === 'back') for (const z of [8, 9, 10]) dab(right ? 14 + 7 : 13 - 5, z, '#ffffff'); // looking to our left
  }
  return m;
}

/** A paw hooked over an edge, toes toward us. */
export function paw() {
  const m = new Blocks(10, 16, 9);
  m.paint((x, y, z) => {
    const p = [x + 0.5, y + 0.5, z + 0.5];
    if (round(p, [5, 4.4, 3.6], [4.9, 4.4, 3.7], 4)) return y < 7 ? cream : fur;
    if (y > 4 && round(p, [5, 11, 4], [4, 6, 3.8], 5)) return fur;
  });
  for (const x of [3, 6]) for (const z of [1, 2, 3]) for (let y = 0; y < 3; y++) if (m.get(x, y, z)) { m.set(x, y, z, facing(toe, cream)); break; }
  return m;
}

/** A thick tail that comes up and curls over, cream along the inside. */
export const TAIL = [15, 4, 1];
export function tail() {
  const m = new Blocks(20, 9, 24);
  const spine = Array.from({ length: 60 }, (_, i) => { // up the right side, over the top, tip tucked in on the left
    const t = i / 59, a = -0.8 + t * 4.7, R = 5.6 - t * 2.4;
    return [10.4 + R * Math.cos(a), 14 + R * Math.sin(a), 3.5 + 1.1 * Math.sin(t * 2.6) - t * 0.5, t];
  });
  m.paint((x, y, z) => {
    if (Math.hypot(x + 0.5 - 10.4, z + 0.5 - 14) < 3.6 && Math.abs(y + 0.5 - 4.5) < 3) return cream; // no hole in the roll
    let best = 9, on = 0, inside = false;
    for (const [sx, sz, r, t] of spine) {
      const q = Math.hypot(x + 0.5 - sx, z + 0.5 - sz, (y + 0.5 - 4.5) * 0.86) / r;
      if (q < best) { best = q; on = t; inside = Math.hypot(x + 0.5 - 10.4, z + 0.5 - 14) < Math.hypot(sx - 10.4, sz - 14) - 1.4; }
    }
    if (best <= 1) return on > 0.72 || inside ? cream : fur;
    if (z < 11 && Math.abs(x + 0.5 - 14.6) < 3.6 && Math.abs(y + 0.5 - 4.5) < 3.4) return fur;
  });
  return m;
}

/** The body, sitting. The head goes on at `neck`. */
export const SIT = { middle: [13, 14, 0], neck: [13, 11, 21] };
export function sitting() {
  const m = new Blocks(26, 34, 26);
  const near = (v, lo, hi) => v >= lo && v < hi;
  m.paint((x, y, z) => {
    const a = Math.abs(x - 12.5), p = [a, y + 0.5, z + 0.5];
    const back = 19 + (22 - z) * 0.46, wide = 6.6 + (22 - z) * 0.1;
    if (z >= 3 && z < 23 && a < wide && y >= 9 && y < back && Math.max(0, a - wide + 2.2) + Math.max(0, y - back + 2.6) + Math.max(0, 11 - y) * 0.7 < 2.7) return fur;
    if (round(p, [7.6, 21, 6.2], [4.6, 8, 6.4], 3)) return fur; // haunches
    if (z < 13 && near(a, 1.2, 6) && near(y, 7, 12)) return fur; // front legs
    if (round(p, [3.7, 7.4, 1.8], [2.9, 4.4, 2.1], 5) || round(p, [8.6, 13, 1.7], [2.9, 5.4, 2], 5)) return cream; // paws
  });
  m.paint((x, y, z, now) => {
    if (!now) return;
    const a = Math.abs(x - 12.5);
    if (near(z, 19, 22) || (y < 12 && near(z, 13, 19) && a < z - 12.2)) return scarf;
    if ((y < 13 && z > 7 && a < 5.2) || (z < 6 && y < 13) || z < 3) return cream;
  });
  for (const x of [8, 10, 15, 17]) for (let y = 0; y < 8; y++) if (m.get(x, y, 1)) { for (const z of [1, 2]) if (m.get(x, y, z)) m.set(x, y, z, facing(toe, cream)); break; }
  return m;
}

/**
 * The same dog, small, for walking around in the cards. Stands on the ground at `PUP`.
 * mood is what the eyes do: 'open', 'happy' or 'away'.
 */
export const PUP = [7, 9, 0];
export function pup(mood = 'open') {
  const m = new Blocks(14, 19, 20);
  const box = (...a) => m.fill(...a);
  for (const x of [[3, 4], [9, 10]]) for (const y of [[6, 7], [14, 15]]) { box(x, y, [0, 1], cream); box(x, y, [2, 3], y[0] < 9 ? cream : fur); } // legs
  box([3, 10], [6, 15], [3, 7], fur);
  box([4, 9], [5, 14], [3, 3], cream);
  box([4, 9], [5, 5], [3, 6], cream); // chest
  box([3, 10], [5, 8], [7, 7], scarf); box([5, 8], [4, 4], [6, 6], scarf); // bandana
  box([1, 12], [2, 8], [8, 14], fur); // head
  box([2, 11], [2, 8], [15, 15], dark);
  for (const [x, z] of [[1, 14], [12, 14], [1, 8], [12, 8]]) for (let y = 2; y < 9; y++) m.set(x, y, z, null);
  box([1, 12], [2, 5], [9, 10], cream); box([2, 11], [2, 6], [8, 8], cream); // cheeks
  box([4, 9], [0, 1], [8, 10], cream); // muzzle
  box([6, 7], [0, 0], [10, 10], ink); // nose
  for (const x of [5, 8]) m.set(x, 0, 8, facing(ink, cream));
  [3, 3, 2, 1].forEach((w, k) => { for (const x of [2, 12 - w]) box([x, x + w - 1], [4, 6], [15 + k, 15 + k], k === 1 ? facing(ear, fur) : fur); }); // ears
  for (const x of [3, 9]) {
    box([x, x + 1], [2, 2], [14, 14], brow);
    if (mood === 'open') { box([x, x + 1], [2, 2], [11, 12], ink); m.set(x, 2, 12, facing('#ffffff', ink)); }
    if (mood === 'away') { box([x + 1, x + 1], [2, 2], [11, 12], ink); box([x, x], [2, 2], [11, 12], facing('#ffffff', ink)); }
    if (mood === 'happy') { box([x, x], [2, 2], [12, 12], ink); m.set(x - 1, 2, 11, ink); m.set(x + 1, 2, 11, ink); }
  }
  box([6, 9], [15, 17], [7, 12], fur); box([5, 8], [14, 16], [11, 13], fur); box([5, 7], [13, 14], [10, 12], cream); // tail
  return m;
}
