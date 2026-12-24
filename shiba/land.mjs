// Mountains, pines and clouds.
import { Blocks } from './blocks.mjs';

/** The same random number every time for the same place. */
export const hash = (x, y, seed) => { let h = (x * 374761393 + y * 668265263 + seed * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Smooth random bumps between 0 and 1. */
export const noise = (x, y, seed) => {
  const [i, j] = [Math.floor(x), Math.floor(y)], [u, v] = [x - i, y - j].map(t => t * t * (3 - 2 * t));
  const [a, b, c, d] = [[0, 0], [1, 0], [0, 1], [1, 1]].map(([p, q]) => hash(i + p, j + q, seed));
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};

export const YAW = 38; // the land is turned, so every block shows two sides
/**
 * A ridge that runs straight across the picture. across and deep are half sizes in blocks,
 * height(s, d) is the ground s blocks right of the middle and d blocks away from us.
 */
export function ridge({ across, deep, tall, height, paint, plant }) {
  const [cos, sin] = [Math.cos(YAW * Math.PI / 180), Math.sin(YAW * Math.PI / 180)];
  const half = Math.ceil((across + deep) * 0.8) + 1;
  const m = new Blocks(half * 2, half * 2, tall);
  for (let x = 0; x < half * 2; x++) for (let y = 0; y < half * 2; y++) {
    const [dx, dy] = [x + 0.5 - half, y + 0.5 - half];
    const s = dx * cos - dy * sin, d = dx * sin + dy * cos;
    if (Math.abs(s) > across || Math.abs(d) > deep) continue;
    const top = Math.min(tall - 1, Math.round(height(s, d)));
    for (let z = Math.max(0, top - 12); z <= top; z++) m.set(x, y, z, paint(s, d, z, top));
    plant?.((up, color) => m.set(x, y, top + up, color), s, d, top, hash(x, y, 7), hash(x, y, 8));
  }
  return m;
}

/** Peaks are [s, height, steepness, d]. */
export const peaks = list => (s, d) => Math.max(...list.map(([at, tall, steep, back = 0]) => tall - steep * Math.abs(s - at) - 1.1 * Math.abs(d - back)));
/** Snow on top, then rock, then grass. */
export const strata = ({ snow, rock, grass }) => (s, d, z, top) => {
  if (z > 23 + 5 * noise(s / 3, d / 3, 5)) return n => (n[2] > 0 || z >= top ? snow : rock[0]);
  if (z > 13 + 5 * noise(s / 4, d / 4, 9)) return rock[noise(s / 2.6, d / 2.6, 3) > 0.5 ? 1 : 0];
  return n => (n[2] > 0 ? grass[noise(s / 4, d / 4, 2) > 0.5 ? 1 : 0] : rock[1]);
};
/** Clouds are heaps of domes: [s, d, radius]. */
export const cloudbank = (base, domes) => ridge({
  across: 34, deep: 3.6, tall: 18, paint: () => '#ffffff',
  height: (s, d) => base + Math.max(0, ...domes.map(([a, b, r]) => Math.sqrt(Math.max(0, r * r - (s - a) ** 2 * 0.7 - (d - b) ** 2)))),
});
