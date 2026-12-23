// Small drawing helpers. Everything here returns SVG strings.
import { readFileSync } from 'node:fs';

// Letter shapes from the typeface Chakra Petch (see OFL.txt): { weight: { letter: [advance, outline] } }, at 100 units per em.
const GLYPHS = JSON.parse(readFileSync(new URL('./glyphs.json', import.meta.url), 'utf8'));

export const n = v => +(+v).toFixed(1);

const tidy = v => +v.toFixed(Math.abs(v) < 2 ? 3 : 1); // opacities and offsets need the extra digits

// SVG spells these few in camelCase. Everything else is kebab-case.
const CAMEL = new Set(['viewBox', 'gradientUnits', 'gradientTransform']);

/** Attributes from an object: camelCase becomes kebab-case, empty values are dropped. */
export const attrs = (o = {}) =>
  Object.entries(o)
    .filter(([, v]) => v !== undefined && v !== null && v !== false)
    .map(([k, v]) => ` ${CAMEL.has(k) ? k : k.replace(/[A-Z]/g, c => '-' + c.toLowerCase())}="${typeof v === 'number' ? tidy(v) : v}"`)
    .join('');

export const el = (tag, a, ...kids) => {
  const inner = kids.flat(9).filter(Boolean).join('');
  return inner ? `<${tag}${attrs(a)}>${inner}</${tag}>` : `<${tag}${attrs(a)}/>`;
};

export const g = (a, ...kids) => el('g', typeof a === 'string' ? { class: a } : a, ...kids);
export const path = (d, a) => el('path', { d, ...a });
export const at = (x, y, ...kids) => g({ transform: `translate(${n(x)} ${n(y)})` }, ...kids);

/** Width of a line of text at a given size. */
export const measure = (str, size, weight = 'bold') => [...str].reduce((w, ch) => w + glyph(weight, ch)[0], 0) * size / 100;

const glyph = (weight, ch) => {
  const shape = GLYPHS[weight][ch];
  if (!shape) throw new Error(`goat/glyphs.json has no ${weight} outline for "${ch}"`);
  return shape;
};

/**
 * Text as outlines. A README image can't load a font, and system fonts differ
 * per machine, so every letter is drawn as a shape.
 */
export const text = (str, { x = 0, y = 0, size = 20, weight = 'bold', anchor = 'start', ...a } = {}) => {
  const w = measure(str, size, weight);
  const x0 = x - (anchor === 'middle' ? w / 2 : anchor === 'end' ? w : 0);
  let pen = 0;
  let d = '';
  for (const ch of str) {
    const [advance, outline] = glyph(weight, ch);
    d += shift(outline, pen, size / 100);
    pen += advance;
  }
  return path(d, { transform: `translate(${n(x0)} ${n(y)})`, ...a });
};

const shift = (d, dx, k) =>
  d.replace(/([MLQC])([^MLQCZ]*)/g, (_, cmd, nums) =>
    cmd + nums.trim().split(/\s+/).map((v, i) => n((i % 2 ? +v : +v + dx) * k)).join(' '));
