// Small helpers. Everything here returns SVG or CSS as text.
import { readFileSync } from 'node:fs';

// Letter shapes from the typeface Chakra Petch (see OFL.txt): { letter: [advance, outline] }, at 100 units per em.
const GLYPHS = JSON.parse(readFileSync(new URL('./glyphs.json', import.meta.url), 'utf8'));

export const n = v => +(+v).toFixed(1);

// SVG spells these in camelCase. Everything else is kebab-case.
const CAMEL = new Set(['viewBox', 'gradientUnits']);
const attrs = o => Object.entries(o)
  .filter(([, v]) => v !== undefined && v !== null && v !== false)
  .map(([k, v]) => ` ${CAMEL.has(k) ? k : k.replace(/[A-Z]/g, c => '-' + c.toLowerCase())}="${v}"`).join('');

export const el = (tag, a, ...kids) => {
  const inner = kids.flat(9).filter(Boolean).join('');
  return inner ? `<${tag}${attrs(a)}>${inner}</${tag}>` : `<${tag}${attrs(a)}/>`;
};
export const g = (a, ...kids) => el('g', typeof a === 'string' ? { class: a } : a, ...kids);
/** Drawn, but not shown unless the animation says so. */
export const hidden = (name, ...kids) => g({ class: name, visibility: 'hidden' }, ...kids);
export const at = (x, y, ...kids) => g({ transform: `translate(${n(x)} ${n(y)})` }, ...kids);
export const stops = list => list.map(([offset, color, opacity]) => el('stop', { offset, stopColor: color, stopOpacity: opacity }));

/** Text as outlines, because a picture in a README can't load a font. */
export const text = (str, { x = 0, y = 0, size = 16, middle, ...a } = {}) => {
  let pen = 0, d = '';
  for (const ch of str) {
    if (!GLYPHS[ch]) throw new Error(`shiba/glyphs.json has no outline for "${ch}"`);
    const [advance, outline] = GLYPHS[ch];
    d += outline.replace(/([MLQC])([^MLQCZ]*)/g, (_, cmd, nums) => cmd + nums.trim().split(/\s+/).map((v, i) => n((i % 2 ? +v : +v + pen) * size / 100)).join(' '));
    pen += advance;
  }
  return el('path', { d, transform: `translate(${n(x - (middle ? pen * size / 200 : 0))} ${n(y)})`, ...a });
};

const flat = list => (typeof list[0] === 'number' ? [list] : list.flatMap(flat)); // lists of moves inside lists of moves are fine
/** A looping timeline written in seconds: play('.tail', 20, [[0, 'opacity:0'], [4, 'opacity:1']]). */
export const play = (selector, seconds, list, { ease = 'ease-in-out', delay = 0, more = '' } = {}) => {
  const name = 'k' + selector.replace(/[^a-z0-9]+/gi, '-');
  return `@keyframes ${name}{${flat(list).map(([t, css]) => `${+(100 * t / seconds).toFixed(2)}%{${css}}`).join('')}}${selector}{animation:${name} ${seconds}s ${ease} ${delay}s infinite${more}}`;
};
/** Show something only during the given [from, to] seconds, with hard cuts. */
export const during = (selector, seconds, spans, on = 'visible', off = 'hidden') =>
  play(selector, seconds, [[0, `visibility:${spans.some(([a]) => a === 0) ? on : off}`], ...spans.flatMap(([a, b]) => [a && [a, `visibility:${on}`], b < seconds && [b, `visibility:${off}`]]).filter(Boolean)], { ease: 'step-end' });
/** The opposite: hide it during those seconds. */
export const except = (selector, seconds, spans) => during(selector, seconds, spans, 'hidden', 'visible');

/**
 * Something pops up at `from` and shrinks away at `to`, out of its own 0,0. If `to` comes first, it goes away and then comes back.
 * Needs a group `name` around a group `name-pop`.
 */
export const pop = (name, seconds, from, to) => {
  const [small, big, full] = [0.1, 1.12, 1].map(k => (k === 1 ? 'transform:none' : `transform:scale(${k})`));
  const up = [[from, small], [from + 0.16, big], [from + 0.28, full]], away = [[to, full], [to + 0.2, small]];
  return from < to
    ? [during(`.${name}`, seconds, [[from, to + 0.2]]), play(`.${name}-pop`, seconds, [[0, small], up, away, [seconds, small]])]
    : [except(`.${name}`, seconds, [[to + 0.2, from]]), play(`.${name}-pop`, seconds, [[0, full], away, up, [seconds, full]])];
};

const spot = ([x, y], [w, h] = [1, 1]) => `transform:translate(${n(x)}px,${n(y)}px) scale(${w},${h})`;
/**
 * Moves something from place to place, for timelines that run at an even pace (ease: 'linear').
 * wait stays put, jump flies in an arc that clears both ends by `high` and lands with a squash, lift rises fast and settles.
 */
export const wait = (at, t) => [[t, spot(at)]];
export const jump = (a, b, from, to, high) => {
  const top = Math.min(a[1], b[1]) - high, [up, down] = [Math.sqrt(a[1] - top), Math.sqrt(b[1] - top)];
  const arc = Array.from({ length: 9 }, (_, i) => { const k = i / 8, v = k * (up + down) - up; return [from + (to - from) * k, spot([a[0] + (b[0] - a[0]) * k, top + v * v])]; });
  return [...arc, [to + 0.06, spot(b, [1.1, 0.86])], [to + 0.15, spot(b)]];
};
export const lift = (a, b, from, to) => Array.from({ length: 6 }, (_, i) => { const k = 1 - (1 - i / 5) ** 3; return [from + (to - from) * i / 5, spot([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k])]; });

/** Anyone who asked their system for less motion gets a still picture. */
export const STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}';
