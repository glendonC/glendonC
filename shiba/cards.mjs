// The two project cards. In both, the dog acts and the tool draws it.
// They hold still while the top picture sets up the joke. When you ask REALLY?, they answer:
// this run went badly, because the dog got distracted and said it was done anyway.
// To change the words, edit `lines`, `note` and `remark`.
import { DOUBT, LOOP } from './agent.mjs';
import { draw, place, turn } from './blocks.mjs';
import { PUP, pup } from './dog.mjs';
import { box, link, word } from './props.mjs';
import { STILL, at, during, el, except, g, hidden, jump, lift, n, play, pop, stops, text, wait } from './svg.mjs';

export const [WIDE, HIGH, MARGIN, CORNER] = [408, 250, 4, 16];
const S = 3.6; // size of a block
const YAW = 14; // the charts are turned a little, so they show some depth
const PITCH = 20;

const GREEN = { face: '#35b977', side: '#2a9a62', rim: '#5bd698', ink: '#ffffff' };
const RED = { face: '#ee5a42', side: '#c8432e', rim: '#ff8268', ink: '#ffffff' };
const TREAT = { face: '#f5a623', side: '#d58410', rim: '#ffc65c', ink: '#ffffff' };
const WHITE = { face: '#ffffff', side: '#d3e0ee', rim: '#eef4fb' };
const EMPTY = { face: '#a9d4f7', side: '#8dc0ea', rim: '#c6e4fb' };

/** Where the block at p lands, on a floor that starts at x, y. */
const floor = (x, y) => p => { const [a, b] = place({ size: S, spin: turn({ yaw: YAW }), pivot: [0, 0, 0], light: { pitch: PITCH } })(p); return [x + a, y + b]; };
const from = (a, b) => [b[0] - a[0], b[1] - a[1]];
const model = (m, light, pivot = [0, 0, 0], yaw = YAW) => draw(m, { size: S, spin: turn({ yaw }), pivot, light, shades: 4 });

const LEAVE = DOUBT + 0.2, RESET = LEAVE + 0.4, START = RESET + 1; // the dog hops off, the picture clears, and it lands on the first step
/** A small remark, one or more short lines, centered on x. */
const remark = (lines, x, y) => g('note', lines.map((str, i) => text(str, { x, y: y + i * 15, size: 14.5, middle: true, fill: '#ffffff' })));

/** The dog. It runs with its eyes open, turns to us when it stops, and ends in the given mood. */
const dog = (light, end) => g('dog',
  hidden('run', model(pup('open'), light, PUP, 50)),
  hidden('glad', model(pup('happy'), light, PUP)),
  g('end', model(pup(end), light, PUP)));

// ---- Agent performance. Every bar is a run: tall is good, red failed. The last one is this run.

const seorak = (() => {
  const RUNS = [[11, 'check'], [14, 'check'], [20, 'check'], [27, 'check'], [9, 'cross']], HOP = [26, 8, 8, 26, 26]; // HOP keeps the dog out of the words
  const [w, d, step] = [15, 10, 20.2], last = RUNS.length - 1;
  const on = floor(34, 235);
  const top = (i, z) => on([i * step + w / 2, d / 2, z]);
  const goal = top(last, RUNS[last][0]);

  const LAND = RUNS.map((_, i) => START + i), RISE = 0.4, FLY = 0.42;
  const down = i => [0, on([0, 0, 1])[1] - on([0, 0, RUNS[i][0]])[1]]; // how far a bar sinks to look like an empty one

  return {
    name: 'SEORAK', lines: ['Agent performance.', 'How well did it do?'],
    art: light => {
      const outline = [[0, d], [0, 1], [1, 1], [1, 0], [w - 1, 0], [w - 1, 1], [w, 1]].map(([x, y]) => from(on([0, 0, 0]), on([x, y, 0])));
      const line = z => { const [a, b] = [on([-2, d, z]), on([101, d, z])]; return el('path', { d: `M${n(a[0])} ${n(a[1])}L${n(b[0])} ${n(b[1])}`, stroke: '#ffffff', strokeOpacity: z ? 0.28 : 0.6, strokeWidth: 1.5 }); };
      return [
        el('clipPath', { id: 'ground' }, el('path', { d: `M-20-240L${outline.map(([x, y]) => `${n(x)} ${n(y + 0.4)}`).join('L')}L${n(outline.at(-1)[0] + 20)}-240z` })), // bars come up out of the ground
        [0, 9.5, 19, 28.5].map(line),
        RUNS.map(([h, icon], i) => at(...on([i * step, 0, 0]),
          g({ clipPath: 'url(#ground)' }, g(`b${i}`, model(box(w, d, h, { ...(icon === 'check' ? GREEN : RED), icon }), light))),
          hidden(`e${i}`, model(box(w, d, 1, EMPTY), light)))),
        remark(['this run'], goal[0], goal[1] - 80),
        at(...goal, dog(light, 'away')),
      ];
    },
    style: () => {
      const spot = (i, z) => from(goal, top(i, z));
      const start = [spot(0, 1)[0] - 64, spot(0, 1)[1] + 12], away = [96, 60];
      const turned = LAND.slice(0, last).map((t, i) => [t + RISE * 0.6, LAND[i + 1] - FLY]);
      const caught = LAND[last] + RISE + 0.2;
      return [
        play('.dog', LOOP, [
          wait([0, 0], 0),
          jump([0, 0], away, LEAVE, LEAVE + 0.5, 24).slice(0, 9),
          RUNS.map(([h], i) => [
            jump(i ? spot(i - 1, RUNS[i - 1][0]) : start, spot(i, 1), LAND[i] - FLY, LAND[i], HOP[i]).slice(0, 9),
            lift(spot(i, 1), spot(i, h), LAND[i], LAND[i] + RISE),
          ]),
          wait([0, 0], LOOP),
        ], { ease: 'linear' }),
        RUNS.map(([h], i) => [
          play(`.b${i}`, LOOP, [wait([0, 0], 0), wait([0, 0], RESET), wait(down(i), RESET + 0.35), lift(down(i), [0, 0], LAND[i], LAND[i] + RISE), wait([0, 0], LOOP)], { ease: 'linear' }),
          during(`.e${i}`, LOOP, [[RESET + 0.35, LAND[i]]]),
        ]),
        during('.run', LOOP, [[LEAVE, LEAVE + 0.5], ...LAND.map((t, i) => [t - FLY, (turned[i] ?? [caught])[0]])]),
        during('.glad', LOOP, turned),
        except('.end', LOOP, [[LEAVE, caught]]),
        except('.note', LOOP, [[LEAVE, caught + 0.15]]),
      ];
    },
  };
})();

// ---- Agent understanding. Every step it took becomes a box, including the one it won't mention.

const salidium = (() => {
  const STEPS = [
    { at: [0, 0], icon: 'prompt', ink: '#1f4a86' },
    { at: [27, 0], icon: 'code', ink: '#1f78d1' },
    { at: [58, 14], icon: 'bone', ...TREAT, note: ['got', 'distracted'] },
    { at: [86, 0], icon: 'say', ink: '#1f4a86', note: ['said done!'] },
  ];
  const [w, d, h] = [17, 9, 12], last = STEPS.length - 1, fun = 2; // the step it won't mention
  const on = floor(26, 233);
  const top = i => on([STEPS[i].at[0] + w / 2, d / 2, STEPS[i].at[1] + h]);

  const LAND = [0, 1, 2, 4.4].map(t => START + t), FLY = 0.5;

  return {
    name: 'SALIDIUM', lines: ['Understand your agent.', 'What did it really do?'],
    art: light => [
      STEPS.slice(1).map((s, i) => {
        const was = STEPS[i].at, rise = s.at[1] - was[1], long = Math.floor(s.at[0] - was[0] - w - 1);
        return at(...on([was[0] + w + 0.5, d / 2 - 1, was[1] + h / 2]), g(`l${i}`, g(`l${i}-pop`, model(link(long, rise, '#ffffff', '#cfe6e2'), light, [0, 0, 2.5 - Math.min(0, rise)]))));
      }),
      STEPS.map(({ at: [x, z], note, ...look }, i) => at(...top(i), g(`p${i}`, g(`p${i}-pop`, model(box(w, d, h, { ...WHITE, ...look }), light, [w / 2, d / 2, h]))))),
      STEPS.map(({ at: [x, z], note }, i) => { const [a, b] = on([x + w / 2, 0, z]); return note && g(`n${i}`, remark(note, a, b + 16)); }),
      at(...top(last), dog(light, 'happy')),
    ],
    style: () => {
      const spot = i => from(top(last), top(i));
      const start = [spot(0)[0] - 66, spot(0)[1] + 30], away = [80, 70];
      const joy = [0.45, 0.8, 1.15].map(t => LAND[fun] + t), stop = LAND[fun + 1] - FLY - 0.1;
      const end = LAND[last] + 0.35;
      return [
        play('.dog', LOOP, [
          wait([0, 0], 0),
          jump([0, 0], away, LEAVE, LEAVE + 0.5, 22).slice(0, 9),
          STEPS.map((_, i) => [
            jump(i ? spot(i - 1) : start, spot(i), LAND[i] - FLY, LAND[i], i === 1 ? 7 : 22),
            i === fun ? joy.map(t => jump(spot(i), spot(i), t, t + 0.25, 11).slice(0, 9)) : [],
          ]),
          wait([0, 0], LOOP),
        ], { ease: 'linear' }),
        STEPS.map((_, i) => pop(`p${i}`, LOOP, LAND[i] - 0.04, RESET)),
        STEPS.slice(1).map((_, i) => pop(`l${i}`, LOOP, LAND[i + 1] - FLY + 0.08, RESET)),
        [fun, last].map(i => except(`.n${i}`, LOOP, [[RESET, LAND[i] + 0.5]])),
        during('.run', LOOP, [[LEAVE, LEAVE + 0.5], [LAND[0] - FLY, LAND[fun] + 0.2], [stop, end]]),
        during('.glad', LOOP, [[LAND[fun] + 0.2, stop]]),
        except('.end', LOOP, [[LEAVE, end]]),
      ];
    },
  };
})();

export const cards = { seorak, salidium };
export function card(t, { name, lines, art, style }) {
  const light = { ...t.dog, pitch: PITCH };
  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', width: WIDE, height: HIGH, viewBox: `0 0 ${WIDE} ${HIGH}` },
    el('style', {}, style(), STILL),
    el('defs', {},
      el('linearGradient', { id: 'wall', x2: 0, y2: 1 }, stops(t[name.toLowerCase()].map((c, i) => [i, c]))),
      el('clipPath', { id: 'frame' }, el('rect', { x: MARGIN, y: MARGIN, width: WIDE - MARGIN * 2, height: HIGH - MARGIN * 2, rx: CORNER }))),
    g({ clipPath: 'url(#frame)' },
      el('rect', { width: WIDE, height: HIGH, fill: 'url(#wall)' }),
      at(24, 28, draw(word(name, '#ffffff', '#c6dcf2'), { size: 3.4, spin: turn({ yaw: YAW }), pivot: [0, 0, 9], light: { ...t.dog, keyPower: 1.02, pitch: 18 } })),
      lines.map((line, i) => text(line, { x: 25, y: 76 + i * 18.5, size: 15.5, fill: '#ffffff', fillOpacity: i ? 1 : 0.82 })),
      art(light)));
}
