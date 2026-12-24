// Clouds.
import { Blocks } from './blocks.mjs';

/** The same random number every time for the same place. */
export const hash = (x, y, seed) => { let h = (x * 374761393 + y * 668265263 + seed * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

const YAW = 38 * Math.PI / 180; // the clouds are turned, so every block shows two sides
/** A bank of clouds straight across the picture: heaps of domes, each [blocks right of the middle, blocks away from us, radius]. */
export function cloudbank(base, domes, { across = 34, deep = 3.6, tall = 18 } = {}) {
  const [cos, sin] = [Math.cos(YAW), Math.sin(YAW)], half = Math.ceil((across + deep) * 0.8) + 1;
  const m = new Blocks(half * 2, half * 2, tall);
  for (let x = 0; x < half * 2; x++) for (let y = 0; y < half * 2; y++) {
    const [dx, dy] = [x + 0.5 - half, y + 0.5 - half], s = dx * cos - dy * sin, d = dx * sin + dy * cos;
    if (Math.abs(s) > across || Math.abs(d) > deep) continue;
    const top = Math.min(tall - 1, Math.round(base + Math.max(0, ...domes.map(([a, b, r]) => Math.sqrt(Math.max(0, r * r - (s - a) ** 2 * 0.7 - (d - b) ** 2))))));
    for (let z = Math.max(0, top - 12); z <= top; z++) m.set(x, y, z, '#ffffff');
  }
  return m;
}
