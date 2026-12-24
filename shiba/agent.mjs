// The top picture: an AI agent at work. You ask, it types, and it says it's done.
// The two cards below it ask what you'd want to know next.
import { draw, place, turn } from './blocks.mjs';
import { NECK, SIT, TAIL, head, isEye, paw, sitting, tail } from './dog.mjs';
import { DESK, YOU, bone, bubble, desk, laptop, word, you } from './props.mjs';
import { cloudbank, hash } from './sky.mjs';
import { STILL, at, during, el, except, g, hidden, n, play, pop, stops } from './svg.mjs';

const HIGH = 430;
const S = 8; // size of a block
const YAW = 7; // everything is turned a little, so the desk shows some depth
const DESK_AT = [34, 442]; // where the front of the desk meets the floor

const thing = (model, light, { size = S, yaw = YAW, tilt, pivot, ...more }) => draw(model, { size, spin: turn({ yaw, tilt }), pivot, light, ...more });

// ---- what happens, in seconds

export const LOOP = 13; // the cards run on the same clock, and start when you ask REALLY?
export const DOUBT = 5.3;
const ASK = 0.4, LOOK = [0.6, 1.3], WORK = [1.5, 3.3], DONE = 3.5, DUCK = 6.1, PEEK = [6.55, 7.05], PICK = 7.2, END = 12.2;
const AWAY = [[DOUBT + 0.4, PEEK[0]], [PEEK[1], END + 0.4]];

const still = 'transform:none';
const moves = (name, ...list) => play(name, LOOP, [[0, still], list, [LOOP, still]]);
const up = y => (y ? `transform:translateY(${-y}px)` : still);
const beats = (from, to, beat, move, rest = still) => [Array.from({ length: Math.round((to - from) / beat) }, (_, i) => [[from + i * beat, rest], [from + (i + 0.5) * beat, move(i)]]), [to, rest]];
const taps = (from, to, beat, high, rest = 0) => beats(from, to, beat, () => up(rest + high), up(rest));
const wag = (from, to, beat, angle) => beats(from, to, beat, i => `transform:rotate(${i % 2 ? -angle : angle}deg)`);
const drift = (seconds, x) => [[0, `transform:translateX(${-x}px)`], [seconds / 2, `transform:translateX(${x}px)`], [seconds, `transform:translateX(${-x}px)`]];

const style = () => [
  // You ask. The dog looks at you, then gets to work.
  moves('.you', taps(ASK, ASK + 0.3, 0.3, 12), [DOUBT, still], [DOUBT + 0.25, 'transform:rotate(6deg)'], [END, 'transform:rotate(6deg)'], [END + 0.3, still]),
  pop('ask', LOOP, ASK, DOUBT - 0.3),
  except('.ahead', LOOP, [LOOK]), during('.toyou', LOOP, [LOOK]),
  moves('.paw0', taps(...WORK, 0.26, 11)),
  moves('.paw1', taps(WORK[0] + 0.13, WORK[1], 0.26, 11)),
  moves('.laptop', taps(...WORK, 0.13, -1.5)),
  during('.busy', LOOP, [WORK]),
  pop('think', LOOP, WORK[0], WORK[1]),
  [0, 1, 2].map(i => play(`.dot${i}`, 0.9, [[0, `opacity:${i ? 0 : 1}`], [i * 0.3, 'opacity:1'], [(i + 1) * 0.3, `opacity:${i > 1 ? 1 : 0}`]], { ease: 'step-end' })),
  // Done! Really? It looks away, ducks behind the laptop, and comes back up with a bone.
  pop('done', LOOP, DONE, END),
  during('.glad', LOOP, [[DONE, DOUBT + 0.15]]),
  moves('.tail', wag(DONE, DOUBT, 0.3, 12), wag(PICK + 0.8, END, 0.8, 7)),
  pop('doubt', LOOP, DOUBT, END),
  during('.shut', LOOP, [[DOUBT + 0.15, AWAY[0][0]]]),
  during('.away', LOOP, AWAY), during('.back', LOOP, [PEEK]),
  during('.bone', LOOP, [[PICK, END + 0.25]]),
  moves('.head', taps(...WORK, 0.52, -4),
    [DUCK, still], [DUCK + 0.3, up(-34)], [PICK, up(-34)], [PICK + 0.35, up(22)], taps(PICK + 0.7, PICK + 2.14, 0.36, -4, 22), taps(PICK + 2.9, END - 0.3, 0.36, -4, 22), [END, up(22)],
    [END + 0.25, up(-34)], [END + 0.3, up(-34)], [END + 0.6, still]),
  [0, 1].map(i => play(`.c${i}`, 17 + i * 6, drift(17 + i * 6, i ? -12 : 12))),
  [0, 1, 2].map(i => play(`.t${i}`, 2.4 + i * 0.7, [[0, 'opacity:.3'], [1.2 + i * 0.35, 'opacity:1'], [2.4 + i * 0.7, 'opacity:.3']])),
];

// ---- the night sky

const stars = () => g({ fill: '#e8f2ff' }, Array.from({ length: 52 }, (_, i) => {
  const [x, y, r] = [n(-415 + 830 * hash(i, 1, 1)), n(8 + 250 * hash(i, 2, 1) ** 1.2), hash(i, 3, 1) > 0.8 ? 3 : 2];
  return el('rect', { class: `t${i % 3}`, x, y, width: r, height: r });
}));
const moon = (x, y, size) => at(x, y, Array.from({ length: 9 }, (_, row) => {
  const half = [2, 3, 4, 4, 4, 4, 4, 3, 2][row] + 0.5;
  return el('rect', { x: n(-half * size), y: n((row - 4.5) * size), width: n(half * 2 * size), height: size + 0.4, fill: '#f4f1dc' });
}), [[-2, -2, 2, 2], [1, 1, 2, 1], [-1, 2, 1, 1]].map(([a, b, w, h]) => el('rect', { x: a * size, y: b * size, width: w * size, height: h * size, fill: '#d9d8c4' })));

// ---- the picture

/** view = { left, wide, margin, corner, you, ask, done, talk }: the part of the scene to show, where you stand, where each speech bubble points, and how big the words are. */
export function agent(t, view) {
  const light = t.dog;
  const spot = place({ size: S, spin: turn({ yaw: YAW }), pivot: [DESK.w / 2, 0, 0], light });
  const onDesk = (x, y, z, ...kids) => { const [a, b] = spot([DESK.w / 2 + x, y, z]); return at(DESK_AT[0] + a, DESK_AT[1] + b, ...kids); };
  const neck = place({ size: S, spin: turn({ yaw: YAW }), pivot: SIT.middle, light })(SIT.neck);
  const mouth = place({ size: S, spin: turn({ yaw: 5 }), pivot: [NECK[0], 19, 2], light })([NECK[0], 0, 3]);
  const face = (look, yaw, only) => thing(head(look), light, { yaw, pivot: [NECK[0], 19, 2], only });
  const says = (str, colors, { size = view.talk, yaw = 8, only } = {}) => thing(bubble(str, colors), light, { size, yaw, pivot: [(colors.tail ?? 5) + 0.5, 0, 0], shades: 4, only });
  const bubbleAt = ([x, y], wrap, name, ...kids) => at(x, y, wrap(name, g(`${name}-pop`, ...kids)));
  const cloud = (name, base, domes, y, size) => at(0, y, g(name, thing(cloudbank(base, domes), t.air, { size, yaw: 38, shades: 4, reach: 5, cut: HIGH - y })));
  const [navy, white] = [{ paper: '#1f4a86', edge: '#17386a', ink: '#ffffff' }, { paper: '#ffffff', edge: '#c9d8ea', ink: '#1f4a86' }];
  const dot = i => (x, y, z) => y === 0 && x >= 5 + i * 4 && x < 8 + i * 4 && z > 11 && z < 15; // one of the three dots in "..."

  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', width: view.wide, height: HIGH, viewBox: `${view.left} 0 ${view.wide} ${HIGH}` },
    el('style', {}, style(), STILL),
    el('defs', {},
      el('linearGradient', { id: 'sky', x2: 0, y2: 1 }, stops(t.sky)),
      el('radialGradient', { id: 'screen' }, stops([[0, '#9fd8ff', 0.5], [1, '#9fd8ff', 0]])),
      el('clipPath', { id: 'frame' }, el('rect', { x: view.left + view.margin, width: view.wide - view.margin * 2, height: HIGH, rx: view.corner }))),
    g({ clipPath: 'url(#frame)' },
      el('rect', { x: -423, width: 846, height: HIGH, fill: 'url(#sky)' }),
      t.night && [stars(), moon(352, 196, 5)],
      cloud('c0', 3, [[-28, 0, 7], [-18, 0, 4.5], [-9, 0, 3], [12, 0, 4], [20, 0, 5.5], [29, 0, 7]], 440, 13),
      at(DESK_AT[0] + 128, 314, g('tail', thing(tail(), light, { size: S * 0.9, yaw: -18, pivot: TAIL }))),
      onDesk(0, 19, 7, // the dog, on a chair we can't see
        thing(sitting(), light, { pivot: SIT.middle }),
        at(...neck, g('head',
          g('ahead',
            face({}, 5),
            [['busy', 'half'], ['glad', 'happy'], ['shut', 'shut'], ['away', 'away'], ['back', 'back']].map(([name, eyes]) => hidden(name, face({ eyes }, 5, isEye))),
            at(...mouth, hidden('bone', thing(bone('#dfe9f5', '#a9bfd8'), light, { size: S * 0.86, yaw: 5, tilt: -8, pivot: [18.5, 2, 6.5], shades: 4 })))),
          hidden('toyou', face({}, -24))))),
      t.night && el('ellipse', { cx: DESK_AT[0], cy: 248, rx: 130, ry: 84, fill: 'url(#screen)' }), // light from the laptop
      onDesk(0, 0, 0, thing(desk({ top: '#f4f8fd', wood: '#2f66ab', trim: '#d5e2f1' }), light, { pivot: [DESK.w / 2, 0, 0], shades: 4 })),
      onDesk(0, 1, 4.6, thing(word('AI AGENT', '#ffffff', '#8fb2dc'), light, { size: 5.6, pivot: [27, 3, 0], shades: 3, reach: 2 })),
      [-10, 10].map((x, i) => onDesk(x, 5, DESK.h, g(`paw${i}`, thing(paw(), light, { pivot: [5, 4, 0] })))),
      onDesk(0, 1.5, DESK.h, g('laptop', thing(laptop({ shell: '#e9eff7', dark: '#9fb3ca', sticker: '#ff8a3c' }), light, { pivot: [8.5, 1, 0], shades: 4 }))),
      at(view.you, 446, g('you', thing(you({ hair: '#2f2426', skin: '#e6b18c', top: '#25a086', shade: '#1b8570', jeans: '#34548a', shoes: '#ffffff', ink: '#2a1c1c' }), light, { size: 6.2, yaw: -110, pivot: YOU, shades: 4 }))),
      bubbleAt(view.ask, g, 'ask', says('FIX IT', { ...navy, tail: 14 })),
      bubbleAt(view.ask, hidden, 'doubt', says('REALLY?', { ...navy, tail: 24 }, { size: view.talk * 0.88 })),
      bubbleAt(view.done, hidden, 'think', says('...', { ...white, ink: '#c3d1e2' }, { yaw: -8 }), [0, 1, 2].map(i => g(`dot${i}`, says('...', white, { yaw: -8, only: dot(i) })))),
      bubbleAt(view.done, g, 'done', says('DONE!', white, { yaw: -8 })),
      cloud('c1', 2, [[-29, 1, 7], [-20, 0, 5], [22, 0, 5], [30, 1, 7.5]], 495, 14)));
}
