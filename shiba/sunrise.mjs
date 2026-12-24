// The top picture. You expect the sun to come up behind the mountains, and it's the dog.
// In dark mode it has set, chin on the ridge, and opens one eye when it notices you.
import { draw, turn } from './blocks.mjs';
import { NECK, TAIL, head, isEar, isEye, paw, tail } from './dog.mjs';
import { YAW, cloudbank, hash, peaks, noise, ridge, strata } from './land.mjs';
import { word } from './props.mjs';
import { STILL, at, during, el, except, g, n, play, stops } from './svg.mjs';

const HIGH = 430;
const S = 10; // size of a block
const HEAD = { day: [-4, 276], night: [-4, 293] };
const PAWS = [-150, 146];

const land = (model, light, y, size, cut) => at(0, y, draw(model, { size, spin: turn({ yaw: YAW }), pivot: [model.w / 2, model.w / 2, 0], light, shades: 4, reach: 5, cut: cut - y }));

function mountains(t) {
  const underPaw = s => PAWS.some(x => Math.abs(s - x / S) < 6);
  const pine = (put, s, d, top, a, b) => {
    if (top > 15 || d < -4.4 || a < 0.72 || Math.abs(s) < 5 || (underPaw(s) && d < 1.6)) return; // nothing in front of his mouth
    const tall = Math.abs(s) < 10 ? 2 : 2 + (b > 0.5);
    for (let i = 1; i <= tall; i++) put(i, t.near.pine[i === tall ? 0 : 1]);
  };
  const [farPeaks, nearPeaks] = [peaks([[-19, 30, 1.2], [24, 33, 1.2], [-38, 25, 0.9], [41, 24, 1]]), peaks([[-32, 36, 1.7, 0.5], [33, 32, 1.5, 0.5], [-43, 25, 1.3], [25, 21, 1.5], [43, 22, 1.2]])];
  return {
    far: land(ridge({ across: 45, deep: 3.4, tall: 40, paint: strata(t.far), height: (s, d) => Math.max(farPeaks(s, d), 9) + 4 * noise(s / 3, d / 3, 1) - 2 }), t.land, 352, S, 330),
    near: land(ridge({ across: 45, deep: 5.4, tall: 42, paint: strata(t.near), plant: pine, height: (s, d) => Math.max(nearPeaks(s, d), 11 - 0.3 * Math.abs(d)) + 4 * noise(s / 3.2, d / 3.2, 4) * Math.min(1, Math.abs(s) / 22) - 1 }), t.land, 404, S, 425),
  };
}
const clouds = t => ({
  far: land(cloudbank(4, [[-28, 0, 4], [-19, 0, 4.5], [-9, 0, 3], [12, 0, 4], [20, 0, 4.5], [29, 0, 4]]), t.air, 390, 13, 400),
  near: land(cloudbank(3, [[-29, 1, 5], [-22, 0, 7], [-13, -1, 4], [-5, 0, 3], [3, -1, 4.5], [11, 0, 3], [18, 0, 5.5], [26, 1, 7.5], [32, 0, 5]]), t.air, 478, 14, HIGH),
});

const face = (light, model, yaw, only) => draw(model, { size: S, spin: turn({ yaw }), pivot: NECK, light, only });
/** Both ears on their own, so each can twitch around its own foot. */
const ears = light => [[-86, -178], [98, -172]].map(([x, y], right) =>
  at(x, y, g(`ear${right}`, at(-x, -y, face(light, head(), 7, (a, b, c) => isEar(a, b, c) && a > 13 === !!right)))));

// ---- morning

const DAY = 20; // seconds in a day
const birds = () => [[0, 0], [26, -16], [44, 8], [-20, 14], [66, -8]].map(([x, y], i) =>
  at(x * 1.5, y * 1.5, el('path', { class: `f${i % 3}`, d: 'M-13-4l4-5h4l5 6 5-6h4l4 5h-4l-4-1-5 6-5-6-4 1z', fill: '#2c4d75' })));

const morning = {
  dog: t => {
    const show = (cls, ...art) => g({ class: cls, visibility: 'hidden' }, ...art);
    return [
      at(206, 262, g('tail', draw(tail(), { size: S * 0.85, spin: turn({ yaw: -20 }), pivot: TAIL, light: t.dog }))),
      at(...HEAD.day, g('sun', g('tilt',
        g('ahead',
          face(t.dog, head({ ears: false }), 7),
          ears(t.dog),
          show('blink', face(t.dog, head({ eyes: 'shut' }), 7, isEye)),
          show('glad', face(t.dog, head({ eyes: 'happy' }), 7, isEye))),
        show('right', face(t.dog, head(), 34)),
        show('left', face(t.dog, head(), -24))))),
      PAWS.map((x, i) => at(x, 318, show(`reach${i}`, g(`up${i}`, pawArt(t))))),
    ];
  },
  front: t => PAWS.map((x, i) => at(x, 318, g(`paw${i}`, g(`down${i}`, pawArt(t))))),
  sky: () => at(60, 270, g({ class: 'birds', visibility: 'hidden' }, g('flock', birds()))),
  over: () => el('rect', { class: 'dusk', x: -423, width: 846, height: HIGH, fill: '#0b2a5c', opacity: 0 }),
  style: () => [
    play('.sun', DAY, [[0, 'transform:translateY(300px)'], [0.7, 'transform:translateY(300px)'], [1.7, 'transform:translateY(50px)'], [3.1, 'transform:translateY(50px)'], [3.35, 'transform:translateY(68px)'], [3.65, 'transform:translateY(-12px)'], [3.85, 'transform:translateY(0)'], [3.98, 'transform:translateY(4px)'], [4.2, 'transform:translateY(0)'], [17.3, 'transform:translateY(0)'], [17.5, 'transform:translateY(-6px)'], [18.6, 'transform:translateY(300px)'], [DAY, 'transform:translateY(300px)']]),
    play('.dusk', DAY, [[0, 'opacity:.56'], [0.7, 'opacity:.56'], [1.7, 'opacity:.4'], [3.3, 'opacity:.36'], [3.9, 'opacity:0'], [17.3, 'opacity:0'], [18.8, 'opacity:.56'], [DAY, 'opacity:.56']]),
    play('.glow', DAY, [[0, 'transform:translateY(120px);opacity:.5'], [0.7, 'transform:translateY(120px);opacity:.5'], [1.7, 'transform:translateY(60px);opacity:.8'], [3.3, 'transform:translateY(60px);opacity:.8'], [3.8, 'transform:none;opacity:1'], [17.3, 'transform:none;opacity:1'], [18.8, 'transform:translateY(120px);opacity:.5'], [DAY, 'transform:translateY(120px);opacity:.5']]),
    // One paw, then the other. Each swings up behind the ridge and lands in front of it.
    ...[0, 1].flatMap(i => {
      const [up, off] = [3.7 + i * 0.24, 17 + i * 0.16], high = 'transform:translateY(-34px)', low = 'transform:translateY(80px)';
      return [
        during(`.reach${i}`, DAY, [[up - 0.18, up], [off + 0.12, off + 0.4]]),
        play(`.up${i}`, DAY, [[0, low], [up - 0.18, low], [up, high], [off + 0.12, high], [off + 0.4, low], [DAY, low]], { ease: 'linear' }),
        during(`.paw${i}`, DAY, [[up, off + 0.12]]),
        play(`.down${i}`, DAY, [[0, high], [up, high], [up + 0.11, 'transform:none'], [off, 'transform:none'], [off + 0.12, high], [DAY, high]], { ease: 'ease-in' }),
      ];
    }),
    // The ridge gives a little under each paw.
    play('.ridge', DAY, [[0, 'transform:none'], [3.8, 'transform:none'], [3.87, 'transform:translateY(4px)'], [4.03, 'transform:none'], [4.11, 'transform:translateY(4px)'], [4.3, 'transform:none'], [DAY, 'transform:none']]),
    // Startled birds, a look after them, a look the other way, then two puzzled head tilts.
    during('.birds', DAY, [[3.9, 7.4]]),
    play('.flock', DAY, [[0, 'transform:none'], [3.9, 'transform:none'], [7.4, 'transform:translate(400px,-290px)'], [DAY, 'transform:translate(400px,-290px)']], { ease: 'ease-in' }),
    ...[0, 1, 2].map(i => play(`.f${i}`, 0.3 + i * 0.05, [[0, 'transform:none'], [(0.3 + i * 0.05) / 2, 'transform:scaleY(-.6)'], [0.3 + i * 0.05, 'transform:none']])),
    except('.ahead', DAY, [[5.2, 6.9], [7.7, 9.1]]),
    during('.right', DAY, [[5.2, 6.9]]),
    during('.left', DAY, [[7.7, 9.1]]),
    play('.tilt', DAY, [[0, 'transform:none'], [5.2, 'transform:none'], [5.26, 'transform:translate(5px,3px)'], [5.45, 'transform:none'], [7.7, 'transform:none'], [7.76, 'transform:translate(-5px,3px)'], [7.95, 'transform:none'], [9.9, 'transform:none'], [10.12, 'transform:rotate(10deg)'], [11.3, 'transform:rotate(10deg)'], [11.55, 'transform:rotate(-10deg)'], [12.7, 'transform:rotate(-10deg)'], [12.95, 'transform:none'], [DAY, 'transform:none']]),
    during('.blink', DAY, [[2.1, 2.24], [2.42, 2.56], [4.7, 4.84], [9.4, 9.54], [11.4, 11.54], [13.3, 13.44]]),
    during('.glad', DAY, [[14, 16.6]]),
    play('.ear0', DAY, [[0, 'transform:none'], [2.7, 'transform:none'], [2.78, 'transform:rotate(-13deg)'], [2.9, 'transform:none'], [10.6, 'transform:none'], [10.68, 'transform:rotate(-13deg)'], [10.8, 'transform:none'], [DAY, 'transform:none']]),
    play('.ear1', DAY, [[0, 'transform:none'], [12, 'transform:none'], [12.08, 'transform:rotate(13deg)'], [12.2, 'transform:none'], [12.3, 'transform:rotate(13deg)'], [12.42, 'transform:none'], [DAY, 'transform:none']]),
    // The tail goes off when it sees you, calms down, then goes off again.
    play('.tail', DAY, [[0, 'transform:translateY(190px)'], [4.1, 'transform:translateY(190px)'], [4.45, 'transform:translateY(-8px)'], [4.6, 'transform:none'], ...wag(4.7, 8.6, 0.34, 11), ...wag(9.2, 13.6, 1.1, 6), ...wag(13.9, 16.8, 0.3, 13), [17, 'transform:none'], [17.7, 'transform:translateY(190px)'], [DAY, 'transform:translateY(190px)']]),
  ],
};
function wag(from, to, beat, angle) {
  const list = [];
  for (let t = from, i = 0; t < to; t += beat / 2, i++) list.push([n(t * 100) / 100, `transform:rotate(${i % 2 ? -angle : angle}deg)`]);
  return [...list, [to, 'transform:none']];
}

// ---- night

const NIGHT = 16;
const PEEK = [10, 12.6]; // one eye opens
const sleeping = {
  dog: t => [
    at(206, 270, g('tail', draw(tail(), { size: S * 0.85, spin: turn({ yaw: -20 }), pivot: TAIL, light: t.dog }))),
    at(...HEAD.night, g('breath',
      face(t.dog, head({ eyes: 'shut', ears: false }), 7),
      ears(t.dog),
      g({ class: 'peek', visibility: 'hidden' }, face(t.dog, head({ eyes: ['shut', 'open'] }), 7, isEye)))),
  ],
  front: t => PAWS.map(x => at(x, 318, pawArt(t))),
  sky: t => [
    g({ fill: '#e8f2ff' }, Array.from({ length: 46 }, (_, i) => {
      const [x, y, r] = [n(-415 + 830 * hash(i, 1, 1)), n(8 + 190 * hash(i, 2, 1) ** 1.3), hash(i, 3, 1) > 0.8 ? 3 : 2];
      return el('rect', { class: `s${i % 3}`, x, y, width: r, height: r });
    })),
    moon(-143, 46, 5),
  ],
  over: t => at(112, 92, [0, 1, 2].map(i => g(`z z${i}`, draw(word('Z', '#eaf3ff', '#8fb4dc'), { size: 2.6, spin: turn({ yaw: -18 }), light: { ...t.dog, keyPower: 1, skyPower: 0.8 } })))),
  style: () => [
    play('.breath', 4, [[0, 'transform:none'], [1.8, 'transform:translateY(5px)'], [4, 'transform:none']]),
    during('.peek', NIGHT, [PEEK]),
    play('.ear1', NIGHT, [[0, 'transform:none'], [5.4, 'transform:none'], [5.48, 'transform:rotate(13deg)'], [5.6, 'transform:none'], [5.7, 'transform:rotate(13deg)'], [5.82, 'transform:none'], [NIGHT, 'transform:none']]),
    play('.tail', NIGHT, [[0, 'transform:none'], ...wag(PEEK[0] + 0.5, PEEK[1] - 0.4, 0.5, 8), [NIGHT, 'transform:none']]),
    ...[0, 1, 2].map(i => play(`.s${i}`, 2.4 + i * 0.7, [[0, 'opacity:.3'], [1.2 + i * 0.35, 'opacity:1'], [2.4 + i * 0.7, 'opacity:.3']])),
    '@keyframes z{0%{transform:translate(0,0) scale(.5);opacity:0}15%{opacity:1}70%{opacity:1}100%{transform:translate(52px,-62px) scale(1.25);opacity:0}}',
    ...[0, 1, 2].map(i => `.z${i}{transform:translate(${i * 19}px,${-i * 23}px) scale(${0.6 + i * 0.25});animation:z 4.2s linear ${-i * 1.4}s infinite}`),
  ],
};
const moon = (x, y, size) => at(x, y, Array.from({ length: 9 }, (_, row) => {
  const half = [2, 3, 4, 4, 4, 4, 4, 3, 2][row] + 0.5;
  return el('rect', { x: n(-half * size), y: n((row - 4.5) * size), width: n(half * 2 * size), height: size + 0.4, fill: '#f4f1dc' });
}), [[-2, -2, 2, 2], [1, 1, 2, 1], [-1, 2, 1, 1]].map(([a, b, w, h]) => el('rect', { x: a * size, y: b * size, width: w * size, height: h * size, fill: '#d9d8c4' })));

// ---- the picture

const pawArt = t => draw(paw(), { size: S - 0.5, spin: turn({ yaw: 6 }), pivot: [5, 4, 0], light: t.dog });

/**
 * wide is how much of the scene to show, less for phones. margin is the clear edge around it:
 * all three pictures have the same one, so they line up with even gaps however they wrap.
 */
export function sunrise(t, { wide, margin, corner }) {
  const act = t.asleep ? sleeping : morning;
  const [rock, cloud] = [mountains(t), clouds(t)];
  const drift = i => play(`.c${i}`, 17 + i * 6, [[0, `transform:translateX(${i ? 14 : -14}px)`], [8.5 + i * 3, `transform:translateX(${i ? -14 : 14}px)`], [17 + i * 6, `transform:translateX(${i ? 14 : -14}px)`]]);
  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', width: wide, height: HIGH, viewBox: `${-wide / 2} 0 ${wide} ${HIGH}` },
    el('style', {}, act.style(), drift(0), drift(1), STILL),
    el('defs', {},
      el('linearGradient', { id: 'sky', x2: 0, y2: 1 }, stops(t.sky)),
      el('radialGradient', { id: 'glow' }, stops([[0, t.glow[0], 0.95], [0.4, t.glow[0], 0.6], [0.72, t.glow[1], 0.28], [1, t.glow[1], 0]])),
      el('clipPath', { id: 'frame' }, el('rect', { x: margin - wide / 2, width: wide - margin * 2, height: HIGH, rx: corner }))),
    g({ clipPath: 'url(#frame)' },
      el('rect', { x: -423, width: 846, height: HIGH, fill: 'url(#sky)' }),
      t.asleep && act.sky(t),
      el('ellipse', { class: 'glow', cy: 230, rx: 430, ry: 260, fill: 'url(#glow)' }),
      rock.far, g('c0', cloud.far),
      !t.asleep && act.sky(t),
      act.dog(t),
      g('ridge', rock.near, act.front(t)),
      g('c1', cloud.near),
      act.over(t)));
}
