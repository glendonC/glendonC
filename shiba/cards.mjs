// The two project cards. The dog is the coding agent. To change the words, edit `lines`.
import { draw, place, turn } from './blocks.mjs';
import { NECK, SIT, TAIL, head, isEye, sitting, tail } from './dog.mjs';
import { studio, day } from './light.mjs';
import { ROOM, coin, scrap, stacks, strip, withPaper, withStick, word } from './props.mjs';
import { STILL, at, during, el, except, g, play, stops, text } from './svg.mjs';

export const [WIDE, HIGH, MARGIN, CORNER] = [408, 250, 4, 16];
const DOG = 4; // size of the dog's blocks
const LOOP = 9; // seconds

const flat = (model, light, size, yaw, pivot) => draw(model, { size, spin: turn({ yaw }), pivot, light, shades: 4 });
const shadow = (x, y, rx, ry) => el('ellipse', { cx: x, cy: y, rx, ry, fill: 'url(#shadow)' });

/** The sitting dog: a tail, a body, and whatever goes on the neck. */
function dog(light, yaw, ...heads) {
  const spot = place({ size: DOG, spin: turn({ yaw }), pivot: SIT.middle, light });
  return [
    at(...spot(SIT.rump), g('tail', draw(tail(), { size: DOG * 0.85, spin: turn({ yaw: yaw + 165 }), pivot: TAIL, light }))),
    flat(sitting(), light, DOG, yaw, SIT.middle),
    at(...spot(SIT.neck), heads),
  ];
}
/** A head that holds something, so its grid is wider than usual. */
const face = (light, model, yaw, only) => draw(model, { size: DOG, spin: turn({ yaw }), pivot: [NECK[0] + ROOM, 19, 2], light, shades: 5, only: only && ((x, y, z) => only(x - ROOM, y, z)) });

// The meter is running. Three stacks keep growing while he offers you a stick.
const PILE = [138, 226], COIN = 2.8;
const START = [[13, 25, 6], [35, 25, 7], [24, 26, 9], [29, 15, 7], [18, 14, 5], [40, 14, 4], [7, 13, 3], [24, 6, 2], [35, 6, 1]];
const DROPS = [2, 1, 2, 0, 2, 1, 0, 2, 1, 0, 2]; // which stack each coin lands on
const seorak = {
  name: 'SEORAK', lines: ['See what your AI agent cost,', 'and what you got for it.'],
  art: light => {
    const spot = place({ size: COIN, spin: turn({ yaw: 24 }), pivot: [24, 16, 0], light });
    const high = START.map(([, , coins]) => coins);
    const drops = DROPS.map((s, i) => at(...spot([START[s][0], START[s][1], 2 * high[s]++]), g(`coin c${i}`, el('use', { href: '#coin' }))));
    return [
      shadow(142, 222, 120, 26), shadow(302, 224, 104, 26),
      at(...PILE, flat(stacks(START), light, COIN, 24, [24, 16, 0]), drops),
      at(298, 214, dog(light, 12, g('nod',
        face(light, withStick(head({ eyes: 'happy' })), 2),
        g({ class: 'stare', visibility: 'hidden' }, face(light, withStick(head({ eyes: 'open' })), 2, isEye))))),
    ];
  },
  defs: light => el('g', { id: 'coin' }, flat(coin(), light, COIN, 24, [6, 6, 0])),
  style: () => [
    ...DROPS.map((_, i) => {
      const t = 0.5 + i * 0.46;
      return play(`.c${i}`, LOOP, [[0, 'opacity:0;transform:translateY(-20px)'], [t, 'opacity:0;transform:translateY(-20px)'], [t + 0.03, 'opacity:1;transform:translateY(-18px)'], [t + 0.17, 'opacity:1;transform:none'], [t + 0.24, 'opacity:1;transform:translateY(-4px)'], [t + 0.32, 'opacity:1;transform:none'], [LOOP - 0.5, 'opacity:1;transform:none'], [LOOP - 0.25, 'opacity:0;transform:none'], [LOOP, 'opacity:0;transform:translateY(-20px)']], { ease: 'ease-in' });
    }),
    play('.tail', 0.36, [[0, 'transform:rotate(-12deg)'], [0.18, 'transform:rotate(12deg)'], [0.36, 'transform:rotate(-12deg)']]),
    play('.nod', LOOP, [[0, 'transform:none'], [1.4, 'transform:none'], [1.65, 'transform:rotate(7deg)'], [2.9, 'transform:rotate(7deg)'], [3.15, 'transform:rotate(-7deg)'], [4.5, 'transform:rotate(-7deg)'], [4.75, 'transform:none'], [LOOP, 'transform:none']]),
    during('.stare', LOOP, [[6.3, 8.5]]), // the coins stop, and so does the smile
  ],
};

// Caught in the act. He looks away, checks whether you are still there, and looks away again.
const salidium = {
  name: 'SALIDIUM', lines: ['See what your AI agent did,', 'without reading it all.'],
  art: light => {
    const page = (model, x, y, yaw) => at(x, y, flat(model, light, 3.6, yaw, [model.w / 2, 18, 0]));
    const bit = (seed, yaw, size = 3.6) => flat(scrap(seed), light, size, yaw, [4, 3, 0]);
    const hat = at(-8, -62, bit(4, -20, 4));
    return [
      page(strip({ long: 112, bend: x => 5 * Math.sin(x / 15), lift: x => 1.2 * Math.sin(x / 5) }), 196, 204, 8),
      shadow(304, 216, 96, 24),
      at(298, 208, dog(light, 14,
        g('away', face(light, withPaper(head({ eyes: 'half', mouth: 'flat' })), -30), hat),
        g({ class: 'caught', visibility: 'hidden' }, face(light, withPaper(head({ eyes: 'open', mouth: 'flat' })), 6), hat))),
      page(strip({ long: 58, bend: x => 3 * Math.sin(x / 11 + 2), lift: x => 1.1 * Math.sin(x / 4) }), 118, 238, 10),
      at(236, 240, bit(5, 70)), at(384, 236, bit(6, 20)),
      [[64, 180, 3], [146, 170, 7], [208, 180, 2]].map(([x, y, seed], i) => at(x, y, g(`bit b${i}`, bit(seed, seed * 20)))),
    ];
  },
  style: () => [
    except('.away', LOOP, [[3.4, 5.2]]),
    during('.caught', LOOP, [[3.4, 5.2]]),
    play('.tail', LOOP, [[0, 'transform:none'], [3.8, 'transform:none'], [4.1, 'transform:rotate(12deg)'], [4.4, 'transform:none'], [4.7, 'transform:rotate(12deg)'], [5, 'transform:none'], [LOOP, 'transform:none']]),
    // The scraps settle slowly. They start below the words, so they never cross them.
    ...[0, 1, 2].map(i => play(`.b${i}`, 6 + i, [[0, 'opacity:0;transform:translate(12px,-32px) rotate(-20deg)'], [0.5, 'opacity:1;transform:translate(8px,-28px) rotate(-14deg)'], [1.5, 'opacity:1;transform:translate(-10px,-16px) rotate(14deg)'], [2.4, 'opacity:1;transform:translate(6px,-6px) rotate(-8deg)'], [3, 'opacity:1;transform:none'], [5.2 + i, 'opacity:1;transform:none'], [6 + i, 'opacity:0;transform:none']], { delay: -i * 1.7 })),
  ],
};

export const cards = { seorak, salidium };
export function card(t, { name, lines, art, defs, style }) {
  const light = studio(t);
  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', width: WIDE, height: HIGH, viewBox: `0 0 ${WIDE} ${HIGH}` },
    el('style', {}, style(), STILL),
    el('defs', {},
      el('linearGradient', { id: 'wall', x2: 0, y2: 1 }, stops(t[name.toLowerCase()].map((c, i) => [i, c]))),
      el('radialGradient', { id: 'shadow' }, stops([[0, '#001428', 0.36], [0.6, '#001428', 0.2], [1, '#001428', 0]])),
      el('clipPath', { id: 'frame' }, el('rect', { x: MARGIN, y: MARGIN, width: WIDE - MARGIN * 2, height: HIGH - MARGIN * 2, rx: CORNER })),
      defs?.(light)),
    g({ clipPath: 'url(#frame)' },
      el('rect', { width: WIDE, height: HIGH, fill: 'url(#wall)' }),
      art(light),
      at(24, 40, draw(word(name, '#ffffff', '#c6dcf2'), { size: 4.2, spin: turn({ yaw: 14 }), pivot: [0, 0, 9], light: { ...day.land, pitch: 18 } }))),
    lines.map((line, i) => text(line, { x: 25, y: 103 + i * 20, size: 15.5, fill: '#ffffff' })));
}
