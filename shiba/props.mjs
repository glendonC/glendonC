// Things around the dog: block letters, coins, paper, a stick.
import { Blocks } from './blocks.mjs';
import { hash } from './land.mjs';

const TYPE = {
  A: '.#####. ####### ##...## ##...## ####### ####### ##...## ##...## ##...##',
  D: '######. ####### ##...## ##...## ##...## ##...## ##...## ####### ######.',
  E: '####### ####### ##..... ######. ######. ##..... ##..... ####### #######',
  I: '## ## ## ## ## ## ## ## ##',
  K: '##..### ##.###. #####.. ####... ####... #####.. ##.###. ##..### ##...##',
  L: '##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### ######',
  M: '##.....## ###...### ####.#### ######### ##.###.## ##..#..## ##.....## ##.....## ##.....##',
  O: '.#####. ####### ##...## ##...## ##...## ##...## ##...## ####### .#####.',
  R: '######. ####### ##...## ##...## ####### ######. ##.###. ##..### ##...##',
  S: '.#####. ####### ##...## ####... .#####. ...#### ##...## ####### .#####.',
  U: '##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.',
  Z: '####### ####### ....### ...###. ..###.. .###... ###.... ####### #######',
};
/** A word as standing block letters, nine blocks tall. */
export function word(str, front, side) {
  const rows = Array.from({ length: 9 }, (_, r) => [...str].map(ch => TYPE[ch].split(' ')[r]).join('.'));
  return new Blocks(rows[0].length, 3, 9).paint((x, y, z) => (rows[8 - z][x] === '#' ? n => (n[1] < 0 ? front : side) : undefined));
}

const GOLD = { top: '#ffd65c', ring: '#f2a81d', edge: ['#e99a12', '#ffc533'] };
/** Coins at x, y. Each one is a dark block and a light one, so they can be counted. */
const pile = (m, x, y, coins) => {
  for (let z = 0; z < coins * 2; z++) {
    const cx = x + (hash(z >> 1, x, 5) > 0.7 ? 1 : 0); // nobody stacks coins perfectly
    m.paint((i, j, k) => {
      const r = Math.hypot(i + 0.5 - cx, j + 0.5 - y);
      if (k === z && r <= 5.4) return n => (n[2] > 0 ? (r > 3 && r < 4.2 ? GOLD.ring : GOLD.top) : GOLD.edge[z % 2]);
    });
  }
  return m;
};
export const coin = () => pile(new Blocks(13, 12, 2), 6, 6, 1);
export const stacks = list => list.reduce((m, [x, y, coins]) => pile(m, x, y, coins), new Blocks(48, 33, 40));

const PAPER = '#ffffff', PRINT = '#7f95ad';
const printed = dark => (dark ? n => (n[2] > 0 ? PRINT : PAPER) : PAPER);
/** A long strip of transcript on the floor. bend(x) makes it wander, lift(x) makes it ripple. */
export function strip({ long, bend, lift }) {
  const m = new Blocks(long, 40, 5);
  for (let x = 0; x < long; x++) for (let j = 0; j < 11; j++) {
    const z = Math.max(0, Math.round(lift(x)));
    const line = j % 2 === 1 && x % 26 > 1 && x % 26 < 8 + 17 * hash(j, (x / 26) | 0, 3);
    for (let k = 0; k <= z; k++) m.set(x, Math.round(12 + bend(x)) + j, k, printed(line && k === z));
  }
  return m;
}
/** A torn bit of a page. */
export const scrap = seed => new Blocks(9, 7, 1).paint((x, y) => (Math.hypot(x - 4, (y - 3) * 1.3) + hash(x, y, seed) * 1.6 < 4.6 ? printed(y % 2 && x > 1 && x < 7) : undefined));

/** Put something in the dog's mouth. Adds ROOM blocks on both sides of the head to fit it. */
export const ROOM = 10;
const holding = fill => h => {
  const m = new Blocks(h.w + ROOM * 2, h.d, h.h);
  h.each((x, y, z, color) => color && m.set(x + ROOM, y, z, color));
  fill(m);
  return m;
};
export const withStick = holding(m => {
  for (let x = 3; x < 45; x++) for (const y of [1, 2, 3]) for (const z of [2, 3]) m.set(x, y, z, z === 3 ? '#9c6238' : '#82512f');
  for (const [x, z] of [[41, 4], [42, 5], [43, 5], [42, 6], [43, 6], [44, 6]]) m.set(x, 2, z, '#58b67c');
});
export const withPaper = holding(m => {
  for (let x = 27; x < 35; x++) for (let z = 0; z < 3; z++) m.set(x, 1, z, z === 1 && x > 27 && x < 34 ? PRINT : PAPER);
});
