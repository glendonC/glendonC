// The main picture: a year of days, a sky, and one unimpressed goat.
import { el, g, path, at, text, n } from './draw.mjs';
import { layout, column, landFills, landStyle } from './island.mjs';
import { goat } from './goat.mjs';
import { skyFills, glow, cloud, star, bird, aurora, bubble } from './sky.mjs';
import { awake, sleeping, loop, STILL } from './motion.mjs';

const SIZE = 13; // hex radius
const TALLEST = 116;
const DEPTH = 190;
const CEILING = -60; // how far back the biggest day may stand before the goat leaves the frame
const GOAT = 4.1;

const BUILD = 2.6; // seconds for the year to assemble, oldest day first
const LIFT = 3; // when the biggest day shoots up
const REMARKS = ['meh.', 'still meh.'];
const TALK = 12; // seconds between remarks

const STARS = [[-300, -190, 1.7], [-215, -120, 1.1], [-352, -70, 1.4], [205, -245, 1.3], [330, -170, 1.7], [255, -92, 1.1], [372, -30, 1.4], [-118, -250, 1.1], [196, -266, 1.6], [-385, 40, 1.1], [350, 90, 1.4], [150, -160, 1.1], [-250, -245, 1.3], [-150, -205, 1], [290, -240, 1.1], [-390, -140, 1.2], [395, 30, 1], [40, -180, 1]];
const FLOCK = [[-262, -196, 10], [-236, -210, 9], [-240, -178, 9], [-208, -220, 8], [-220, -162, 8]];

const pine = (c, t) => at(c.x, c.y - c.z, [
  path('M-1.3 0V-4H1.3V0Z', { fill: t.tree[2] }),
  path('M0 -15L-6.6 -4.4L0 -1.6ZM0 -22L-5 -11.6L0 -9.4Z', { fill: t.tree[0] }),
  path('M0 -15L6.6 -4.4L0 -1.6ZM0 -22L5 -11.6L0 -9.4Z', { fill: t.tree[1] }),
]);

const campfire = (c, t, i) => at(c.x, c.y - c.z, g(`e${i % 3}`,
  el('circle', { cy: -2, r: 19, fill: 'url(#fire)' }),
  path('M0 -9L3.4 -2.4L0 0.4L-3.4 -2.4Z', { fill: t.fire }), path('M0 -5L1.7 -1.8L0 -0.2L-1.7 -1.8Z', { fill: '#ffe9b8' })));

/** Remarks take turns: pop up, stay for three seconds, shrink away. Only the first shows in the still version. */
const saying = i => {
  const cycle = TALK * REMARKS.length;
  const pct = seconds => `${n((100 * seconds) / cycle)}%`;
  return `@keyframes say${i}{0%{transform:scale(0)}${pct(0.3)}{transform:scale(1.12)}${pct(0.5)},${pct(3.2)}{transform:none}${pct(3.5)},100%{transform:scale(0)}}`
    + `.say${i}{transform-box:fill-box;transform-origin:8% 100%;${i ? 'transform:scale(0);' : ''}animation:say${i} ${cycle}s ${n(LIFT + 1.6 + i * TALK)}s infinite backwards}`;
};

const NIGHT = [
  ...[0, 1, 2].map(i => loop(`.s${i}`, 1.7 + i * 0.6, { opacity: 0.25 }, { opacity: 1 }, { delay: -i })),
  ...[0, 1, 2].map(i => loop(`.e${i}`, [0.37, 0.53, 0.44][i], { opacity: 0.72 }, { opacity: 1 })),
  loop('.a0', 7, { transform: 'translateX(-12px)', opacity: 0.55 }, { transform: 'translateX(12px)', opacity: 1 }),
  loop('.a1', 9.5, { transform: 'translateX(14px)', opacity: 0.7 }, { transform: 'translateX(-10px)', opacity: 0.3 }),
];
const DAY = [
  ...[0, 1, 2].map(i => loop(`.f${i}`, 0.42 + i * 0.07, { transform: 'scaleY(1)' }, { transform: 'scaleY(.3)' }, { delay: -i * 0.3 })),
  loop('.flock', 21, { transform: 'translate(-26px,10px)' }, { transform: 'translate(34px,-8px)' }),
];

/** view = [x, y, width, height]. Phones get the same drawing, cropped closer. */
export function scene(days, t, view) {
  const cells = layout(days, { size: SIZE, tallest: TALLEST, depth: DEPTH, ceiling: CEILING });
  const summit = cells.find(c => c.peak);
  const wooded = c => !c.peak && c.level > 0.1 && c.level < 0.3 && c.ring > 3 && (c.q * 53 + c.r * 97 + 5000) % 6 === 0;
  const camp = c => t.fire && !c.peak && !wooded(c) && c.level > 0.03 && c.level < 0.24 && c.ring > 2 && (c.q * 31 + c.r * 17 + 9000) % 29 === 0;
  const animal = goat({ u: GOAT, ...t.goat, asleep: t.asleep });

  // Far columns first, so near ones overlap them. Each one waits its turn in the calendar.
  const land = [...cells].sort((a, b) => a.y - b.y || a.x - b.x).map(c => {
    const born = (((cells.length - 1 - c.ago) / (cells.length - 1)) * BUILD).toFixed(2);
    const shape = column(c, { size: SIZE, theme: t });
    return el('g', { class: 'day', style: `animation-delay:${born}s` }, c.peak
      ? g('lift', shape, at(c.x, c.y - c.z, animal.legs, g('torso', animal.body, animal.head)))
      : [shape, wooded(c) && pine(c, t), camp(c) && campfire(c, t, c.ago)]);
  });

  const [, , w, h] = view;
  const k = w / 840; // pull the sky in on narrow crops
  const head = [summit.x, summit.y - summit.z - 15 * GOAT];

  const style = [
    landStyle,
    '@keyframes rise{from{transform:translateY(70px);opacity:0}}.day{animation:rise .6s cubic-bezier(.2,1.35,.4,1) backwards}',
    `@keyframes lift{from{transform:translateY(${n(summit.z - 6)}px)}}.lift{animation:lift .75s cubic-bezier(.25,1.7,.45,1) ${LIFT}s backwards}`,
    `@keyframes squash{0%,100%{transform:none}25%{transform:scaleY(.8)}60%{transform:scaleY(1.1)}}.torso{transform-box:fill-box;transform-origin:50% 100%;animation:squash .8s ease-out ${LIFT}s}`,
    ...REMARKS.map((_, i) => saying(i)),
    `@keyframes gone{to{visibility:hidden}}.gone{animation:gone .01s ${LIFT + 1}s forwards}`, // stop painting what is now hidden
    loop('.bob', 4.5, { transform: 'translateY(-4px)' }, { transform: 'translateY(4px)' }),
    loop('.c0', 19, { transform: 'translateX(-14px)' }, { transform: 'translateX(16px)' }),
    loop('.c1', 26, { transform: 'translateX(18px)' }, { transform: 'translateX(-14px)' }),
    ...(t.asleep ? NIGHT : DAY), t.asleep ? sleeping({ every: TALK, from: LIFT + 1.2 }) : awake(),
    STILL,
  ].join('');

  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', viewBox: view.join(' '), width: w, height: h },
    `<style>${style}</style>`,
    el('defs', {}, skyFills(t), landFills(t, SIZE, [40, 206])),
    glow(0, -150 * k, 30, 265 * k, 175), glow(1, 165 * k, 0, 250 * k, 190), glow(2, 0, -80, 330 * k, 200),
    t.asleep
      ? [aurora(k, 1), aurora(k, 0), g({ fill: t.sky }, STARS.map(([x, y, r], i) => star(x * k, y, r, i)))]
      : g({ class: 'flock', fill: 'none', stroke: t.sky, strokeWidth: 1.7, strokeLinecap: 'round' }, FLOCK.map(([x, y, s], i) => bird(x * k, y, s, i))),
    at(222 * k, -158, el('circle', { r: 88, fill: 'url(#orb-glow)' }), el('circle', { r: 33, fill: 'url(#orb)' })),
    cloud(-292 * k, -62, 6.6, 0, 'c0', t),
    cloud(292 * k, -96, 6, 1, 'c1', t),
    g('bob',
      land,
      at(head[0] + 10.5 * GOAT, head[1] - 9 * GOAT, REMARKS.map((words, i) => bubble(words, t, `say${i}`))),
      t.asleep && at(head[0] - 10.5 * GOAT, head[1] - 2 * GOAT, g({ class: 'zs', fill: t.sky },
        [0, 1, 2].map(i => g(`z${i}`, text('z', { size: 17 + i * 5 })))))),
    cloud(-250 * k, 128, 8.2, 1, 'c1', t),
    cloud(256 * k, 142, 8, 0, 'c0', t),
    cloud(-10 * k, 192, 7, 2, 'c1', t),
  ) + '\n';
}
