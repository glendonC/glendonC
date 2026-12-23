// Isometric drawing: x runs down-right, y runs down-left, z is up.
// You always see three sides of a thing: its top, its front (facing down-left) and its side (facing down-right).
import { g, path, n } from './draw.mjs';
import { mix } from './color.mjs';

const COS = Math.sqrt(3) / 2;

/** u is pixels per unit. shade is the color that shadows lean towards. */
export function iso(u, shade, { flip = false } = {}) {
  const [front, side] = flip ? [0.34, 0.13] : [0.13, 0.34]; // a mirrored object still has to be lit from the left
  const point = (x, y, z) => [(x - y) * COS * u, ((x + y) / 2 - z) * u];
  const p = (...q) => point(...q).map(n).join(' ');

  const face = (pts, fill, a) => path(`M${pts.map(q => p(...q)).join('L')}Z`, { fill, stroke: fill, strokeWidth: 0.6, strokeLinejoin: 'round', ...a });

  const box = (x, y, z, w, d, h, color) => [
    face([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]], color),
    face([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]], mix(color, shade, front)),
    face([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]], mix(color, shade, side)),
  ];

  /** A flat rectangle painted on a front face. */
  const paint = (x, y, z, w, h, fill) => face([[x, y, z], [x + w, y, z], [x + w, y, z + h], [x, y, z + h]], fill);

  const plane = (a, b, c, d) => (x, y, z, ...kids) =>
    g({ transform: `matrix(${[a, b, c, d].map(v => +(v * u).toFixed(3)).join(' ')} ${p(x, y, z)})` }, ...kids);

  return {
    point, face, box, paint,
    onFront: plane(COS, 0.5, 0, 1), // flat artwork, laid onto a front face
    onSide: plane(COS, -0.5, 0, 1),
    onTop: plane(COS, 0.5, -COS, 0.5),
  };
}
