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
export const at = (x, y, ...kids) => g({ transform: `translate(${n(x)} ${n(y)})` }, ...kids);
export const stops = list => list.map(([offset, color, opacity]) => el('stop', { offset, stopColor: color, stopOpacity: opacity }));

/** Text as outlines, because a picture in a README can't load a font. */
export const text = (str, { x = 0, y = 0, size = 16, ...a } = {}) => {
  let pen = 0, d = '';
  for (const ch of str) {
    if (!GLYPHS[ch]) throw new Error(`shiba/glyphs.json has no outline for "${ch}"`);
    const [advance, outline] = GLYPHS[ch];
    d += outline.replace(/([MLQC])([^MLQCZ]*)/g, (_, cmd, nums) => cmd + nums.trim().split(/\s+/).map((v, i) => n((i % 2 ? +v : +v + pen) * size / 100)).join(' '));
    pen += advance;
  }
  return el('path', { d, transform: `translate(${n(x)} ${n(y)})`, ...a });
};

/** A looping timeline written in seconds: play('.tail', 20, [[0, 'opacity:0'], [4, 'opacity:1']]). */
export const play = (selector, seconds, list, { ease = 'ease-in-out', delay = 0, more = '' } = {}) => {
  const name = 'k' + selector.replace(/[^a-z0-9]+/gi, '-');
  return `@keyframes ${name}{${list.map(([t, css]) => `${+(100 * t / seconds).toFixed(2)}%{${css}}`).join('')}}${selector}{animation:${name} ${seconds}s ${ease} ${delay}s infinite${more}}`;
};
/** Show something only during the given [from, to] seconds, with hard cuts. */
export const during = (selector, seconds, spans, on = 'visible', off = 'hidden') =>
  play(selector, seconds, [[0, `visibility:${spans.some(([a]) => a === 0) ? on : off}`], ...spans.flatMap(([a, b]) => [a && [a, `visibility:${on}`], b < seconds && [b, `visibility:${off}`]]).filter(Boolean)], { ease: 'step-end' });
/** The opposite: hide it during those seconds. */
export const except = (selector, seconds, spans) => during(selector, seconds, spans, 'hidden', 'visible');

/** Anyone who asked their system for less motion gets a still picture. */
export const STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}';
