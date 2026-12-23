// Timelines written in seconds, compiled to CSS keyframes.
// Only transform and opacity move, so the picture stays cheap to animate.
import { n } from './draw.mjs';

const css = o => Object.entries(o).map(([k, v]) => `${k}:${v}`).join(';');

/**
 * Pose-to-pose animation, the way stickers move: hold a pose, snap to the next.
 * poses = [[seconds, { transform, opacity }], ...], and the first must start at 0.
 */
export function poses(selector, loop, list, { snap = 0.14, ease = 'cubic-bezier(.3,1.5,.5,1)', origin } = {}) {
  const name = 'k' + selector.replace(/[^a-z0-9]+/gi, '-');
  const pct = t => `${+(100 * Math.min(t, loop) / loop).toFixed(3)}%`;
  const frames = [];
  list.forEach(([t, pose, own = snap], i) => {
    if (i) frames.push([t, list[i - 1][1]]);
    frames.push([i ? t + own : 0, pose]);
  });
  frames.push([loop, list[0][1]]);
  const last = list.at(-1);
  if (css(last[1]) !== css(list[0][1])) frames.splice(-1, 0, [loop - snap, last[1]]);
  const body = frames.map(([t, p]) => `${pct(t)}{${css(p)}}`).join('');
  return `@keyframes ${name}{${body}}${selector}{animation:${name} ${n(loop)}s ${ease} infinite${origin ? `;transform-box:fill-box;transform-origin:${origin}` : ''}}`;
}

/** Simple back-and-forth or drifting loops. */
export const loop = (selector, seconds, from, to, { ease = 'ease-in-out', delay = 0, origin, alternate = true } = {}) => {
  const name = 'k' + selector.replace(/[^a-z0-9]+/gi, '-');
  return `@keyframes ${name}{from{${css(from)}}to{${css(to)}}}${selector}{animation:${name} ${seconds}s ${ease} ${delay}s infinite${alternate ? ' alternate' : ''}${origin ? `;transform-box:fill-box;transform-origin:${origin}` : ''}}`;
};

/** Eyes open: a slow double blink now and then, and an ear that flicks. */
export const awake = () => {
  const blink = (on, off) => [[0, { opacity: on }], [3.1, { opacity: off }], [3.3, { opacity: on }], [3.5, { opacity: off }], [3.7, { opacity: on }]];
  const flick = [[0, 'none'], [4.4, 'rotate(-16deg)'], [4.55, 'none'], [4.7, 'rotate(-16deg)'], [4.85, 'none']].map(([t, transform]) => [t, { transform }]);
  return [
    '.shut{opacity:0}',
    poses('.open', 5.2, blink(1, 0), { snap: 0.01, ease: 'linear' }),
    poses('.shut', 5.2, blink(0, 1), { snap: 0.01, ease: 'linear' }),
    poses('.ear', 7.3, flick, { snap: 0.08, origin: '0 50%' }),
  ].join('');
};

/** Eyes shut: breathing, drifting z's, and one eye that opens just long enough to judge you. */
export const sleeping = ({ every, from }) => [
  loop('.head', 1.9, { transform: 'none' }, { transform: 'translateY(1.6px)' }),
  '@keyframes z{0%{transform:translate(0,0) scale(.4);opacity:0}20%{opacity:1}75%{opacity:.9}100%{transform:translate(-30px,-26px) scale(1);opacity:0}}',
  ...[0, 1, 2].map(i => `.z${i}{transform:translate(${-13 * i}px,${-9 * i}px);animation:z 3.6s linear ${n(i * 1.2)}s infinite backwards}`),
  `@keyframes peek{0%,27%{opacity:1}27.5%,100%{opacity:0}}.open{opacity:0;animation:peek ${every}s ${n(from)}s infinite}`,
  `@keyframes unpeek{0%,27%{opacity:0}27.5%,100%{opacity:1}}.shut{animation:unpeek ${every}s ${n(from)}s infinite}`,
  `@keyframes hush{0%,30%{opacity:0}36%,97%{opacity:1}100%{opacity:0}}.zs{animation:hush ${every}s ${n(from)}s infinite backwards}`,
].join('');

/** Anyone who asked their system for less motion gets the still frame. */
export const STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}';
