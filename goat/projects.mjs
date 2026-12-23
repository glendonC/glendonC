// One small island per project. Same goat, different problem.
import { el, g, path, at, text, n } from './draw.mjs';
import { mix } from './color.mjs';
import { iso } from './iso.mjs';
import { column, landFills, landStyle } from './island.mjs';
import { goat } from './goat.mjs';
import { skyFills, glow } from './sky.mjs';
import { awake, poses, loop, STILL } from './motion.mjs';

const W = 408;
const H = 176;
const HEX = 14;
const SQ3 = Math.sqrt(3);

const ORANGE = '#ff8a3c';
const BLUE = '#3f9dea';
const GREEN = '#2fb98a';

/** A nineteen-hex chip off the big island. `level` picks its color from the same scale of land. */
function islet(t, level) {
  const cells = [];
  for (let q = -2; q <= 2; q++) for (let r = -2; r <= 2; r++) {
    const ring = Math.max(Math.abs(q), Math.abs(r), Math.abs(q + r));
    if (ring > 2) continue;
    const dip = ring === 2 ? ((q * 5 + r * 3 + 20) % 3) * 2 : 0;
    cells.push({ q, r, x: SQ3 * HEX * (q + r / 2), y: 1.5 * HEX * r * 0.577, z: 7 - dip, level: level - dip * 0.012, shade: 0, root: 46 - ring * 13 + ((q * 7 + r * 11 + 40) % 5) * 3 });
  }
  return cells.sort((a, b) => a.y - b.y || a.x - b.x).map(c => column(c, { size: HEX, theme: t }));
}

const stand = (x, y, animal, cls = 'torso') => at(x, y, animal.legs, g(cls, animal.body, animal.head));
const flipped = (x, y, animal) => g({ transform: `translate(${n(x)} ${n(y)}) scale(-1 1)` }, animal.legs, g('torso', animal.body, animal.head));

export const projects = [
  {
    id: 'salidium',
    name: 'Salidium',
    lines: ['See what your agent did.', 'Skip the transcript.'],
    level: 0.27,
    art(t) {
      const u = 2.75;
      const { face, onTop, point } = iso(u, t.goat.shade);
      const paper = '#ffffff';
      const ink = mix(t.goat.dark, paper, 0.45);
      const words = (len, y = 0) => [
        path(`M-1 ${y}V${n(len)}`, { class: 'feed', stroke: ink, strokeWidth: 1.7, strokeDasharray: '.62 .88' }),
        path(`M1.1 ${y}V${n(len)}`, { class: 'feed', stroke: ink, strokeWidth: 1.3, strokeDasharray: '.62 2.38' }),
      ];
      // the page lies on the ground, then climbs to the mouth
      const [x0, y0] = point(0, 12, 0.3);
      const [x1, y1] = point(0, 7, 8.8);
      const rise = 9.4;
      const slope = `matrix(${n(0.866 * u * 10) / 10} ${n(0.5 * u * 10) / 10} ${((x0 - x1) / rise).toFixed(3)} ${((y0 - y1) / rise).toFixed(3)} ${n(x1)} ${n(y1)})`;
      const node = (x, y, i, fill) => g(`pop p${i}`, el('rect', { x: x - 8, y: y - 6, width: 16, height: 12, rx: 2, fill }));
      return {
        svg: [
          at(14, 8, [
            stand(0, 0, goat({ u, ...t.goat })),
            face([[-2.3, 26, 0.2], [2.3, 26, 0.2], [2.3, 12, 0.2], [-2.3, 12, 0.2]], mix(paper, t.goat.shade, 0.08)),
            onTop(0, 12, 0.25, words(14)),
            face([[-2.3, 12, 0.2], [2.3, 12, 0.2], [2.3, 6.8, 9], [-2.3, 6.8, 9]], paper),
            g({ transform: slope }, words(rise)),
          ]),
          at(-88, -92, [
            path('M8 0H70L78 8V36L70 44H8L0 36V8Z', { fill: t.panel }),
            el('rect', { x: 76, y: 44, width: 7, height: 7, fill: t.panel }), el('rect', { x: 84.5, y: 52.5, width: 4, height: 4, fill: t.panel }),
            [23, 47].map((x, i) => path(`M${x} 22h8`, { class: `pop p${i * 2 + 1}`, stroke: t.panelInk, strokeWidth: 2.4 })),
            node(15, 22, 0, ORANGE), node(39, 22, 2, BLUE), node(63, 22, 4, GREEN),
            path('M59.5 22L62 24.6L66.6 19.6', { class: 'pop p4', fill: 'none', stroke: '#ffffff', strokeWidth: 2.2 }),
          ]),
        ],
        style: [
          '@keyframes feed{to{stroke-dashoffset:3}}.feed{fill:none;animation:feed 1.1s linear infinite}',
          loop('.chew', 0.19, { transform: 'none' }, { transform: 'translateY(1.7px)' }),
          '.pop{transform-box:fill-box;transform-origin:50% 50%}',
          ...[0, 1, 2, 3, 4].map(i => `.p${i}{animation:pop${i} 5s infinite}@keyframes pop${i}{0%,${4 + i * 8}%{transform:scale(0)}${8 + i * 8}%{transform:scale(1.2)}${11 + i * 8}%,93%{transform:none}97%,100%{transform:scale(0)}}`),
        ],
      };
    },
  },
  {
    id: 'opennook',
    name: 'OpenNook',
    lines: ['Build apps that live in', 'the MacBook notch.'],
    level: 0.5,
    art(t) {
      const { box, face, onFront, onTop, point } = iso(4.15, t.goat.shade);
      const metal = '#e6ebf2';
      const [gx, gy] = point(0, -0.4, 13);
      return {
        svg: at(3, 5, [
          box(-8.5, 0, 0, 17, 10.5, 0.8, metal),
          onTop(-7.3, 0.9, 0.82, el('rect', { width: 14.6, height: 4.8, rx: 0.5, fill: mix(metal, t.goat.dark, 0.62) }), el('rect', { x: 4.6, y: 5.6, width: 5.4, height: 3.2, rx: 0.5, fill: mix(metal, t.goat.shade, 0.22) })),
          box(-8.5, -0.9, 0.8, 17, 0.9, 12.2, metal),
          face([[-8, 0.02, 1.3], [8, 0.02, 1.3], [8, 0.02, 12.6], [-8, 0.02, 12.6]], 'url(#wall)', { stroke: 'none' }),
          onFront(0, 0.03, 12.6, g('notch',
            path('M-4.9 0H4.9V4.1a1.3 1.3 0 0 1 -1.3 1.3H-3.6A1.3 1.3 0 0 1 -4.9 4.1Z', { fill: '#0c0f16' }),
            g('inside',
              el('rect', { x: -3.9, y: 1.4, width: 2.8, height: 2.8, rx: 0.7, fill: ORANGE }),
              [0, 1, 2, 3].map(i => el('rect', { class: `bar b${i}`, x: 0.1 + i * 1.05, y: 1.4, width: 0.62, height: 2.8, rx: 0.3, fill: [BLUE, GREEN, '#ffc866', ORANGE][i] })))),
            path('M-1.7 0H1.7V.35a.6 .6 0 0 1 -.6 .6H-1.1a.6 .6 0 0 1 -.6 -.6Z', { fill: '#0c0f16' })),
          flipped(gx, gy, goat({ u: 2.45, ...t.goat, flip: true, stance: 'ledge' })),
        ]),
        defs: el('linearGradient', { id: 'wall', x1: 0, x2: 1, y1: 0, y2: 1 }, ['#ffb45e', '#3aa7c9', '#1c4f9e'].map((c, i) => el('stop', { offset: i / 2, stopColor: c }))),
        style: [
          `.notch{transform-origin:0 0;animation:notch 5.4s infinite}@keyframes notch{0%,14%{transform:scale(.34,.16)}21%{transform:scale(1.05,1.08)}25%,78%{transform:none}85%,100%{transform:scale(.34,.16)}}`,
          `.inside{animation:inside 5.4s infinite}@keyframes inside{0%,19%{opacity:0}25%,76%{opacity:1}80%,100%{opacity:0}}`,
          ...[0, 1, 2, 3].map(i => loop(`.b${i}`, [0.42, 0.31, 0.5, 0.37][i], { transform: 'scaleY(.25)' }, { transform: 'scaleY(1)' }, { origin: '50% 100%' })),
        ],
      };
    },
  },
  {
    id: 'halora',
    name: 'Halora',
    lines: ['Run your coding agents', 'in VR.'],
    level: 0.36,
    art(t) {
      const { box, paint } = iso(3, t.goat.shade);
      const agent = (x, y, color, i) => at(x, y, g(`agent a${i}`,
        box(-2.6, -2.6, 0, 5.2, 5.2, 5.2, color),
        paint(-1.5, 2.62, 2.5, 0.8, 1.1, t.goat.dark), paint(0.7, 2.62, 2.5, 0.8, 1.1, t.goat.dark)));
      return {
        svg: [
          agent(-50, -44, BLUE, 0),
          agent(54, -52, GREEN, 1),
          stand(2, 6, goat({ u: 2.75, ...t.goat, headset: true }), 'sway'),
          agent(-46, 14, '#ffc25e', 2),
          at(66, -100, g('ping',
            path('M5 0H19L24 5V19L19 24H11L3 31V22L0 19V5Z', { fill: t.bubble }),
            text('!', { x: 12, y: 19, size: 20, anchor: 'middle', fill: t.bubbleInk }))),
        ],
        style: [
          ...[0, 1, 2].map(i => loop(`.a${i}`, 1.8 + i * 0.35, { transform: 'translateY(-5px)' }, { transform: 'translateY(5px)' }, { delay: -i * 0.7 })),
          loop('.sway', 1.6, { transform: 'rotate(-2.5deg)' }, { transform: 'rotate(2.5deg)' }, { origin: '50% 100%' }),
          '.ping{transform-box:fill-box;transform-origin:10% 100%;animation:ping 4.4s infinite}@keyframes ping{0%,30%{transform:scale(0)}36%{transform:scale(1.2)}40%,84%{transform:none}90%,100%{transform:scale(0)}}',
        ],
      };
    },
  },
  {
    id: 'scanmon',
    name: 'Scanmon',
    lines: ['Scan anything.', 'Hatch a creature.'],
    level: 0.085,
    art(t) {
      const enamel = '#ffffff';
      const trim = t.asleep ? BLUE : '#1f5596';
      const { dark, shade, horn } = t.goat;
      const leg = x => el('rect', { x: x - 3, y: 15, width: 6, height: 11, rx: 2.4, fill: horn });
      const spike = (x, lean) => path(`M${x - 4} -13L${x + lean} -27L${x + 4} -12Z`, { fill: horn, stroke: horn, strokeWidth: 2, strokeLinejoin: 'round' });
      return {
        svg: [
          stand(34, -8, goat({ u: 2.75, ...t.goat })),
          at(-26, -2, [
            g('hop',
              g('grow legs', leg(-8), leg(8)),
              path('M17 -5h5a7 7 0 0 1 0 15h-5', { fill: 'none', stroke: trim, strokeWidth: 4.4 }),
              g('grow horns', spike(-9, -6), spike(9, 6)),
              path('M-18 -12V12a18 7 0 0 0 36 0V-12Z', { fill: 'url(#enamel)' }),
              el('ellipse', { cy: -12, rx: 18, ry: 7, fill: trim }), el('ellipse', { cy: -11.2, rx: 15, ry: 5.3, fill: '#5b3a28' }),
              g('grow face', el('rect', { x: -12, y: 0, width: 8, height: 4, rx: 1, fill: dark }), el('rect', { x: 3, y: 0, width: 8, height: 4, rx: 1, fill: dark }))),
            g('scan',
              path('M-29 -24V-32H-21M21 -32H29V-24M29 22V30H21M-21 30H-29V22', { fill: 'none', stroke: t.scan, strokeWidth: 3.2 }),
              el('rect', { class: 'beam', x: -29, y: -30, width: 58, height: 3, fill: t.scan })),
          ]),
        ],
        defs: el('linearGradient', { id: 'enamel', x1: 0, x2: 1, y1: 0, y2: 0 }, [mix(enamel, shade, 0.08), enamel, mix(enamel, shade, 0.42)].map((c, i) => el('stop', { offset: [0, 0.45, 1][i], stopColor: c }))),
        style: [
          '.scan{opacity:0;animation:scan 6s infinite}@keyframes scan{0%,30%{opacity:1}34%,94%{opacity:0}100%{opacity:1}}',
          '.beam{animation:beam 6s infinite}@keyframes beam{0%{transform:none}14%{transform:translateY(56px)}28%,100%{transform:none}}',
          '.grow{transform-box:fill-box;animation:grow 6s infinite}@keyframes grow{0%,31%{transform:scale(0)}36%{transform:scale(1.25)}40%,93%{transform:none}97%,100%{transform:scale(0)}}.legs{transform-origin:50% 0}.horns{transform-origin:50% 100%}.face{transform-origin:50% 50%}',
          '.hop{animation:hop 6s infinite}@keyframes hop{0%,33%{transform:none}38%{transform:translateY(-15px)}43%{transform:translateY(-6px)}48%{transform:translateY(-16px)}53%{transform:translateY(-6px)}58%{transform:translateY(-15px)}63%,92%{transform:translateY(-6px)}97%,100%{transform:none}}',
        ],
      };
    },
  },
];

export function card(project, t) {
  const { svg, style = [], defs } = project.art(t);
  const css = [landStyle, loop('.bob', 3.6, { transform: 'translateY(-2.5px)' }, { transform: 'translateY(2.5px)' }), awake(), ...style, STILL].join('');
  return el('svg', { xmlns: 'http://www.w3.org/2000/svg', viewBox: `0 0 ${W} ${H}`, width: W, height: H },
    `<style>${css}</style>`,
    el('defs', {}, skyFills(t), landFills(t, HEX, [6, 62]), defs),
    glow(0, 74, 104, 74, 62), glow(1, 134, 96, 72, 66), glow(2, 104, 70, 88, 60),
    at(104, 112, g('bob', islet(t, project.level), svg)),
    text(project.name, { x: 208, y: 80, size: 35, fill: t.ink }),
    project.lines.map((line, i) => text(line, { x: 209, y: 106 + i * 21, size: 16.5, weight: 'semibold', fill: t.soft })),
  ) + '\n';
}
