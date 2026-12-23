// A year of GitHub activity as a floating island of hexagonal columns.
// One column is one day. Today is in the middle and the days spiral outwards,
// so the shore is a year ago. Height is the number of contributions that day.
import { el, g, path, n } from './draw.mjs';
import { mix, ramp } from './color.mjs';

const DAY = 86_400_000;
const DAYS = 364;
const SQ3 = Math.sqrt(3);
export const TILT = 0.577; // true isometric: how much depth is squashed on screen

const STEPS = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];

/** Hex coordinates walking outwards from the center, each day next to the day before it. */
function spiral(count, turn, flip) {
  const cells = [[0, 0]];
  for (let ring = 1; cells.length < count; ring++) {
    let [q, r] = [STEPS[4][0] * ring, STEPS[4][1] * ring];
    for (let side = 0; side < 6; side++)
      for (let i = 0; i < ring && cells.length < count; i++) {
        cells.push([q, r]);
        q += STEPS[side][0];
        r += STEPS[side][1];
      }
  }
  return cells.map(([q, r]) => {
    for (let t = 0; t < turn; t++) [q, r] = [-r, q + r];
    return flip ? [r, q] : [q, r];
  });
}

/** The last 364 days, newest first. */
export function lastYear(days) {
  const today = Date.parse(Object.keys(days).sort().at(-1));
  return Array.from({ length: DAYS }, (_, ago) => {
    const date = new Date(today - ago * DAY).toISOString().slice(0, 10);
    return { ago, date, count: days[date] ?? 0 };
  });
}

/**
 * Lay the year out and give every day a height.
 * Heights use the square root, or one 2,000-contribution day would flatten the rest.
 */
export function layout(days, { size, tallest, depth, ceiling }) {
  const year = lastYear(days);
  const max = Math.max(1, ...year.map(d => d.count));
  const peak = year.reduce((a, b) => (b.count > a.count ? b : a)).ago;

  // The island can face twelve ways. Put the summit as far back as the frame allows, so it hides nothing,
  // and to the left, so there is room to talk. This matters more as the biggest day ages and drifts to the shore.
  const place = ([q, r]) => [SQ3 * size * (q + r / 2), 1.5 * size * r * TILT];
  const [turn, flip] = [0, 1, 2, 3, 4, 5].flatMap(t => [[t, false], [t, true]])
    .map(way => ({ way, at: place(spiral(DAYS, ...way)[peak]) }))
    .filter(({ at: [, y] }) => y >= ceiling)
    .sort((a, b) => a.at[1] - b.at[1] || a.at[0] - b.at[0])[0].way;

  const cells = spiral(DAYS, turn, flip);
  const height = count => (count ? 5 + Math.sqrt(count / max) * tallest : 0);
  const heights = new Map(cells.map((c, i) => [c.join(), height(year[i].count)]));
  const rings = Math.max(...cells.map(([q, r]) => Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r))));
  const land = year.map((d, i) => {
    const [q, r] = cells[i];
    const [x, y] = place([q, r]);
    const ring = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r));
    const level = Math.sqrt(d.count / max);
    const z = height(d.count);
    // How boxed in this day is by taller neighbors. Low ground between towers sits in soft shade.
    const shade = STEPS.reduce((sum, [dq, dr]) => sum + Math.min(60, Math.max(0, (heights.get(`${q + dq},${r + dr}`) ?? 0) - z)), 0) / 360;
    return { ...d, q, r, x, y, z, level, ring, shade, peak: i === peak, root: rootOf({ q, r, ring, rings }, depth) };
  });

  // Each side faces one neighbor, and disappears behind it if that neighbor is tall enough.
  const standing = new Map(land.map(c => [`${c.q},${c.r}`, c]));
  const slack = 2 * LOW(size);
  for (const c of land) {
    const cover = (front, hides) => {
      if (!front || !hides(front)) return SEEN;
      return front.ago > c.ago && !front.peak ? NEVER : UNTIL_BUILT; // older days are already standing when this one arrives
    };
    c.sides = [standing.get(`${c.q - 1},${c.r + 1}`), standing.get(`${c.q},${c.r + 1}`)].map(front => ({
      wall: c.z ? cover(front, f => f.z >= c.z) : NEVER,
      rock: cover(front, f => f.root + slack >= c.root),
    }));
  }
  return land;
}

/** When you can see a side: always, never, or only while the island is still being built. */
const [SEEN, UNTIL_BUILT, NEVER] = ['seen', 'until-built', 'never'];

/** Depth of rock under a column: deep in the middle, thin at the shore, slightly ragged. */
const rootOf = ({ q, r, ring, rings }, depth) =>
  depth * Math.pow(1 - ring / (rings + 0.6), 0.8) + 10 + (((q * 37 + r * 91 + 1000) % 17) / 17) * 7;

const HALF = s => (SQ3 / 2) * s;
const LOW = s => (s / 2) * TILT;
const grow = size => size + 0.35; // a hair of overlap hides the seams between neighbors

/** Outlines of a hexagonal column: its top, its left side and its right side. */
export const hex = size => {
  const [w, h] = [HALF(grow(size)), LOW(grow(size))];
  return {
    top: (x, y) => `M${n(x)} ${n(y - 2 * h)}l${n(w)} ${n(h)}v${n(2 * h)}l${n(-w)} ${n(h)}l${n(-w)} ${n(-h)}v${n(-2 * h)}z`,
    // The left side tucks a third of a pixel under the right one, so no seam shows between them.
    left: (x, y, tall) => `M${n(x - w)} ${n(y + h)}l${n(w + 0.3)} ${n(h)}v${n(tall)}l${n(-w - 0.3)} ${n(-h)}z`,
    right: (x, y, tall) => `M${n(x)} ${n(y + 2 * h)}l${n(w)} ${n(-h)}v${n(tall)}l${n(-w)} ${n(h)}z`,
  };
};

const BARE = [{ wall: SEEN, rock: SEEN }, { wall: SEEN, rock: SEEN }];

/** One column: a cap and the two sides that point at you, with rock hanging underneath. */
export function column(c, { size, theme }) {
  const shape = hex(size);
  const lit = mix(ramp(theme.land, c.level), theme.sun, Math.max(0, -c.x) / 1400); // the left shore catches the sun
  const top = mix(lit, theme.shadeLeft, c.shade * theme.nook);
  const side = [shape.left, shape.right];
  const fills = [mix(top, theme.shadeLeft, theme.left), mix(top, theme.shadeRight, theme.right)];
  const sides = c.sides ?? BARE;
  const draw = when => [
    sides.map((s, i) => s.rock === when && path(side[i](c.x, c.y - 1, c.root + 1), { class: i ? 'rr' : 'rl' })),
    sides.map((s, i) => s.wall === when && path(side[i](c.x, c.y - c.z, c.z), { fill: fills[i] })),
    c.z > 34 && sides.map((s, i) => s.wall === when && path(side[i](c.x, c.y - c.z, c.z), { class: 'hz' })),
  ].flat(3).filter(Boolean);
  const passing = draw(UNTIL_BUILT);
  return [
    passing.length > 0 && g('gone', passing),
    draw(SEEN),
    el('use', { href: '#cap', x: c.x, y: c.y - c.z, fill: top, stroke: mix(top, '#ffffff', theme.rim) }),
  ];
}

/** The rock fades out as it goes down, so the island hangs in mist. */
export const landFills = (theme, size, [from, to]) => {
  const fade = (id, [near, far]) => el('linearGradient', { id, gradientUnits: 'userSpaceOnUse', x1: 0, x2: 0, y1: from, y2: to },
    el('stop', { offset: 0, stopColor: near }), el('stop', { offset: 0.55, stopColor: far }), el('stop', { offset: 1, stopColor: far, stopOpacity: 0 }));
  return [
    path(hex(size).top(0, 0), { id: 'cap' }), // the hex every column wears on top, drawn once and reused
    el('linearGradient', { id: 'haze', x1: 0, x2: 0, y1: 0, y2: 1 }, el('stop', { offset: 0.25, stopColor: theme.haze, stopOpacity: 0 }), el('stop', { offset: 1, stopColor: theme.haze, stopOpacity: theme.hazeAmount })),
    fade('rock-l', theme.rock.slice(0, 2)), fade('rock-r', theme.rock.slice(2)),
  ];
};

export const landStyle = '#cap{stroke-width:.7;stroke-linejoin:round}.rl{fill:url(#rock-l)}.rr{fill:url(#rock-r)}.hz{fill:url(#haze)}';
