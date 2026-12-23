// A very small goat made of boxes. (0,0) is the ground between its hooves.
// Seorak is named after a mountain, and this is roughly who lives on it.
import { g } from './draw.mjs';
import { mix } from './color.mjs';
import { iso } from './iso.mjs';

const STANCE = {
  square: [[-2.2, -2.8], [0.7, -2.8], [-2.2, 0.6], [0.7, 0.6]],
  ledge: [[-0.85, -3.6], [-0.85, -1.5], [-0.85, 0.6], [-0.85, 2.7]], // single file, for standing on thin things
};

/** Parts come back separately so each scene can move them on their own. */
export function goat({ u, coat, horn, dark, ear, shade, asleep = false, headset = false, flip = false, stance = 'square' }) {
  const { box, paint, face } = iso(u, shade, { flip });

  const leg = ([x, y]) => [box(x, y, 0, 1.7, 1.7, 1.1, horn), box(x, y, 1.1, 1.7, 1.7, 3.4, coat)];
  // Ibex horns: up off the forehead, back over the neck, then down.
  const curl = x => [box(x, -5.6, 16.4, 1.5, 1.7, 2.6, horn), box(x, -0.4, 15.6, 1.5, 1.8, 3.2, horn), box(x, -5, 18.4, 1.5, 5.6, 1.6, horn)];

  // The pupils are flat bars because real goats have them too.
  const wide = x => paint(x, 4.63, 12.1, 2, 1.1, dark);
  const thin = x => paint(x, 4.63, 12.2, 2, 0.4, dark);
  const eyes = asleep
    ? [thin(-3), g('shut', thin(1)), g('open', wide(1))]
    : [g('open', wide(-3), wide(1)), g('shut', thin(-3), thin(1))];

  const visor = [
    box(-4, 4.6, 11, 8, 1.9, 3.3, '#ffffff'),
    paint(-3.3, 6.52, 11.6, 6.6, 2.1, dark), paint(-2.7, 6.53, 12.9, 2.4, 0.35, '#5fe3ff'),
    face([[4.02, -0.6, 12], [4.02, 4.6, 12], [4.02, 4.6, 13.2], [4.02, -0.6, 13.2]], dark),
  ];

  return {
    legs: STANCE[stance].map(leg),
    body: [
      box(-0.8, -6.6, 8.2, 1.6, 1.2, 2, coat),
      box(-2.8, -5.4, 4.2, 5.6, 8.4, 5.6, coat),
      // a thin shadow where the head overhangs the shoulder
      face([[2.81, -1.8, 7.7], [2.81, 3, 7.7], [2.81, 3, 9.8], [2.81, -1.8, 9.8]], mix(coat, shade, 0.5)),
    ],
    head: g('head',
      box(-6.3, 1.4, 12.4, 2.7, 1.3, 1.5, coat),
      box(-3.7, -1.2, 9, 7.4, 5.8, 6.7, coat),
      curl(-2.9), curl(1.4),
      g('ear', box(3.7, 1.4, 12.4, 2.7, 1.3, 1.5, coat), paint(4.2, 2.72, 12.7, 1.8, 0.9, ear)),
      !headset && eyes,
      g('chew',
        box(-0.8, 4.7, 6.2, 1.6, 1.1, 3, coat), // beard
        box(-2.1, 4.6, 8.9, 4.2, 1.9, 2.7, mix(coat, '#ffffff', 0.5)),
        paint(-1.3, 6.52, 10.3, 0.7, 0.7, dark), paint(0.6, 6.52, 10.3, 0.7, 0.7, dark)),
      headset && visor,
    ),
  };
}
