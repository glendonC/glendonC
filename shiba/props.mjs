// Everything that isn't the dog: letters, speech bubbles, a desk, and the parts of a chart and a diagram.
import { Blocks } from './blocks.mjs';

const TYPE = {
  A: '.#####. ####### ##...## ##...## ####### ####### ##...## ##...## ##...##',
  D: '######. ####### ##...## ##...## ##...## ##...## ##...## ####### ######.',
  E: '####### ####### ##..... ######. ######. ##..... ##..... ####### #######',
  F: '####### ####### ##..... ######. ######. ##..... ##..... ##..... ##.....',
  G: '.#####. ####### ##...## ##..... ##.#### ##.#### ##...## ####### .#####.',
  I: '## ## ## ## ## ## ## ## ##',
  K: '##..### ##.###. #####.. ####... ####... #####.. ##.###. ##..### ##...##',
  L: '##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### ######',
  M: '##.....## ###...### ####.#### ######### ##.###.## ##..#..## ##.....## ##.....## ##.....##',
  N: '##...## ###..## ####.## ####.## ##.#### ##.#### ##..### ##...## ##...##',
  O: '..###.. .#####. ##...## ##...## ##...## ##...## ##...## .#####. ..###..',
  R: '######. ####### ##...## ##...## ####### ######. ##.###. ##..### ##...##',
  S: '.#####. ####### ##...## ####... .#####. ...#### ##...## ####### .#####.',
  T: '######## ######## ...##... ...##... ...##... ...##... ...##... ...##... ...##...',
  U: '##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.',
  X: '##...## ##...## .##.##. ..###.. ..###.. ..###.. .##.##. ##...## ##...##',
  Y: '##....## ##....## .##..##. ..####.. ...##... ...##... ...##... ...##... ...##...',
  '?': '.#####. ####### ##...## ....### ...###. ...##.. ....... ...##.. ...##..',
  '!': '## ## ## ## ## ## .. ## ##',
  '.': '... ... ... ### ### ### ... ... ...',
  ' ': '... ... ... ... ... ... ... ... ...',
};
const rows = str => Array.from({ length: 9 }, (_, r) => [...str].map(ch => TYPE[ch].split(' ')[r] || '...').join('.'));

/** Paint the side that faces us in one color and the rest in another. */
const front = (color, rest) => n => (n[1] < 0 ? color : rest);

/** A word as standing block letters, nine blocks tall. */
export function word(str, face, side) {
  const lines = rows(str);
  return new Blocks(lines[0].length, 3, 9).paint((x, y, z) => (lines[8 - z][x] === '#' ? front(face, side) : undefined));
}

/** A speech bubble. Its tail starts `tail` blocks from the left. */
export function bubble(str, { paper, edge, ink, tail = 5 }) {
  const lines = rows(str), w = lines[0].length + 10, h = 17, drop = 5;
  return new Blocks(w, 3, h + drop).paint((x, y, z) => {
    const up = z - drop;
    if (up < 0) return x >= tail && x < tail + drop + up + 1 ? front(paper, edge) : undefined;
    const [a, b] = [Math.min(x, w - 1 - x), Math.min(up, h - 1 - up)];
    if (a + b < 2) return undefined; // rounded corners
    return front(y === 0 && lines[12 - up]?.[x - 5] === '#' ? ink : paper, edge);
  });
}

/** Small pictures for the front of a box. One letter per block, see INK. */
const ICONS = {
  prompt: ['##.......', '.##......', '..##.....', '...##....', '..##.....', '.##......', '##...####'],
  code: ['...#.....#.#...', '..##....##.##..', '.##....##...##.', '##.....#.....##', '.##...##....##.', '..##.##....##..', '...#.#.....#...'],
  bone: ['.##.....##.', '####...####', '###########', '.#########.', '###########', '####...####', '.##.....##.'],
  say: ['.#########.', '###########', '##.##.##.##', '###########', '.#########.', '..###......', '..#........'],
  check: ['........##', '.......###', '......###.', '##...###..', '###.###...', '.#####....', '..###.....'],
  cross: ['##...##', '###.###', '.#####.', '..###..', '.#####.', '###.###', '##...##'],
};

/** A box in a diagram, or a bar in a chart: `w` wide, `h` tall, with an icon near the top of its front. */
export function box(w, d, h, { face, side, rim, icon, ink }) {
  const art = ICONS[icon], [iw, ih] = art ? [art[0].length, art.length] : [0, 0];
  const [left, top] = [Math.floor((w - iw) / 2), Math.max(1, Math.min(3, Math.floor((h - ih) / 2)))];
  return new Blocks(w, d, h).paint((x, y, z) => {
    if (Math.min(x, w - 1 - x) + Math.min(y, d - 1 - y) < 1) return undefined;
    const edge = rim && (z === 0 || z === h - 1 || x < 1 || x > w - 2);
    const mark = art?.[h - 1 - z - top]?.[x - left] === '#';
    return n => (n[1] < 0 ? (mark ? ink : edge ? rim : face) : n[2] > 0 ? rim ?? side : side);
  });
}

/** What the dog was really doing: two round knobs at each end of a shaft. */
export const bone = (face, side) => new Blocks(37, 5, 13).paint((x, y, z) => {
  const [a, b] = [Math.abs(x - 18), Math.abs(z - 6)];
  return Math.hypot(a - 15, b - 3.4) < 3.2 || (b < 2 && a < 14) ? front(face, side) : undefined;
});

/** An arrow from one box to the next, `long` blocks across. It bends when the next box is higher or lower. */
export function link(long, rise, face, side) {
  const mid = Math.floor(long / 2) - (rise < 0 ? 0 : 2), tall = Math.abs(rise) + 5, [from, to] = rise < 0 ? [tall - 3, 2] : [2, tall - 3];
  return new Blocks(long, 2, tall).paint((x, y, z) => {
    const line = (z === from && x <= mid) || (z === to && x >= mid && x < long - 1) || (x === mid && z >= Math.min(from, to) && z <= Math.max(from, to));
    const tip = Math.abs(z - to) <= long - 1 - x && x >= long - 3;
    return line || tip ? front(face, side) : undefined;
  });
}

/** Whoever is asking. Looks along +y and points the same way. */
export const YOU = [8, 6, 0];
export function you({ hair, skin, top, shade, jeans, shoes, ink }) {
  const m = new Blocks(18, 24, 38);
  for (const x of [4, 9]) m.fill([x, x + 3], [4, 9], [0, 1], shoes).fill([x, x + 3], [4, 7], [2, 11], jeans);
  m.fill([3, 13], [3, 8], [12, 22], top).fill([4, 12], [3, 8], [23, 23], top); // hoodie
  m.fill([3, 13], [3, 8], [12, 12], shade).fill([5, 11], [1, 2], [19, 22], shade).fill([5, 11], [8, 8], [13, 15], shade); // hem, hood and pocket
  m.fill([0, 2], [4, 7], [13, 22], top).fill([0, 2], [4, 7], [11, 12], skin); // left arm
  for (let i = 0; i < 13; i++) m.fill([14, 16], [5 + i, 7 + i], [16, 19].map(z => z + (i >> 1)), i < 10 ? top : skin); // right arm, pointing up at the dog
  m.fill([15, 16], [20, 22], [24, 25], skin);
  m.fill([3, 13], [1, 11], [24, 35], skin); // head
  m.fill([3, 13], [1, 11], [33, 36], hair).fill([3, 13], [1, 5], [27, 33], hair).fill([4, 12], [1, 3], [25, 27], hair).fill([3, 13], [6, 7], [30, 33], hair); // hair
  m.fill([4, 13], [12, 12], [33, 35], hair).fill([5, 12], [2, 9], [37, 37], hair);
  for (const x of [2, 14]) m.fill([x, x], [6, 7], [27, 29], skin); // ears
  for (const x of [5, 10]) m.fill([x, x + 1], [11, 11], [28, 30], n => (n[1] > 0 ? ink : skin)); // eyes
  m.fill([7, 9], [12, 12], [27, 28], skin).fill([6, 10], [11, 11], [25, 26], n => (n[1] > 0 ? ink : skin)); // nose, and a mouth mid-word
  for (const x of [3, 13]) for (const y of [1, 11]) for (const z of [24, 36]) m.set(x, y, z, null);
  return m;
}

/** The dog's desk. */
export const DESK = { w: 52, d: 15, h: 16 };
export const desk = ({ top, wood, trim }) => new Blocks(DESK.w, DESK.d, DESK.h).paint((x, y, z) => {
  if (z >= DESK.h - 2) return n => (n[2] > 0 ? top : trim);
  if (y > 1 && y < 5 && x > 1 && x < DESK.w - 2) return wood;
});

const PAW = ['..#.#..', '#.#.#.#', '#.....#', '..###..', '.#####.', '.#####.'];
/** A very small laptop, seen from behind. */
export const laptop = ({ shell, dark, sticker }) => new Blocks(17, 9, 12).paint((x, y, z) => {
  if (z === 0) return dark;
  if (y < 1 && Math.min(x, 16 - x) + (11 - z) > 0) return front(PAW[8 - z]?.[x - 5] === '#' ? sticker : shell, dark);
});
