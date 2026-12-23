// The air around the island: glows, clouds, stars, birds, northern lights and speech bubbles.
import { el, g, path, at, text, measure, n } from './draw.mjs';
import { hex, TILT } from './island.mjs';

const stops = list => list.map(([color, opacity], i) => el('stop', { offset: `${Math.round((100 * i) / (list.length - 1))}%`, stopColor: color, stopOpacity: opacity }));

export const skyFills = t => [
  t.glow.map((list, i) => el('radialGradient', { id: `glow${i}` }, stops(list))),
  el('radialGradient', { id: 'orb-glow' }, stops([[t.orbGlow, 0.75], [t.orbGlow, 0.25], [t.orbGlow, 0]])),
  el('linearGradient', { id: 'orb', x1: 0, x2: 0, y1: 0, y2: 1 }, stops(t.orb.map(c => [c, 1]))),
  t.fire && el('radialGradient', { id: 'fire' }, stops([[t.fire, 0.7], [t.fire, 0.18], [t.fire, 0]])),
  t.aurora && el('linearGradient', { id: 'aurora', gradientUnits: 'userSpaceOnUse', x1: 0, x2: 0, y1: -286, y2: -120 }, stops(t.aurora)),
];

export const glow = (i, cx, cy, rx, ry) => el('ellipse', { cx, cy, rx, ry, fill: `url(#glow${i})` });

/** Clouds are heaps of small hexes. Each one is a few round puffs, as [column, row, radius] counted in hexes. */
const CLOUDS = [
  [[-4.4, 0.4, 2.5], [-1.4, -0.6, 3.7], [2.2, -0.2, 3.1], [5, 0.5, 2.2]],
  [[-5.2, 0.4, 2.1], [-2.2, -0.2, 3], [1.6, -0.6, 3.9], [5, 0.4, 2.4]],
  [[-2.6, 0.3, 2.2], [0.2, -0.3, 3.1], [3, 0.3, 2]],
];

export const cloud = (x, y, size, kind, cls, t) => {
  const shape = hex(size);
  const [top, left, right, rim] = t.cloud;
  const rows = [];
  for (let row = -4; row <= 4; row++) {
    const bits = [];
    for (let col = -8; col <= 8; col++) {
      const cx = col + (row & 1) / 2;
      const puff = Math.max(...CLOUDS[kind].map(([px, py, r]) => r * r - (cx - px) ** 2 - ((row - py) * 1.25) ** 2));
      if (puff > 0.4) bits.push([Math.sqrt(3) * size * cx, 1.5 * size * TILT * row, Math.round(Math.sqrt(puff) * 2) * size * 0.52]);
    }
    if (bits.length) rows.push(bits.map(([bx, by, tall]) => [bx, by - tall, tall]));
  }
  // Rows from back to front. Within a row nothing overlaps, so each row needs only three shapes.
  return at(x, y, g(cls, rows.map(bits => [
    path(bits.map(b => shape.left(...b)).join(''), { fill: left }),
    path(bits.map(b => shape.right(...b)).join(''), { fill: right }),
    path(bits.map(([bx, by]) => shape.top(bx, by)).join(''), { fill: top, stroke: rim, strokeWidth: 0.5 }),
  ])));
};

export const star = (x, y, r, i) => el('circle', { cx: x, cy: y, r, class: `s${i % 3}` });

export const bird = (x, y, s, i) =>
  at(x, y, path(`M${-s} ${n(-s * 0.3)}Q${n(-s * 0.45)} ${n(-s * 0.75)} 0 0Q${n(s * 0.45)} ${n(-s * 0.75)} ${s} ${n(-s * 0.3)}`, { class: `f${i % 3}` }));

/** Northern lights, drawn as columns because everything here is. k squeezes them into narrow crops. */
export const aurora = (k, i) => {
  let rays = '';
  for (let x = -345; x < 345; x += 11.3) {
    const wave = x / 78 + i * 2.4;
    const foot = -158 - i * 34 + 24 * Math.sin(wave);
    const tall = (62 + 30 * Math.sin(wave * 1.7 + 1) + 12 * Math.sin(wave * 5.3)) * Math.cos((x / 345) * (Math.PI / 2)) ** 0.5;
    rays += `M${n(x * k)} ${n(foot)}v${n(-tall)}h${n(9.4 * k)}v${n(tall)}z`;
  }
  return path(rays, { class: `a${i}`, fill: 'url(#aurora)' });
};

export const bubble = (words, t, cls, size = 28) => {
  const w = n(measure(words, size) + 28);
  return g(cls,
    path(`M8 0H${n(w - 8)}L${w} 8V32L${n(w - 8)} 40H25L5 53L11 40H8L0 32V8Z`, { fill: t.bubble }),
    text(words, { x: w / 2, y: 29, size, anchor: 'middle', fill: t.bubbleInk }));
};
