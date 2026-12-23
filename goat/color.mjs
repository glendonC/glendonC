// Color mixing in OKLab, so pastel blends stay bright instead of going grey in the middle.
const lin = c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const gam = c => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);

const toLab = hex => {
  const [r, g, b] = [1, 3, 5].map(i => lin(parseInt(hex.slice(i, i + 2), 16) / 255));
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [
    0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s,
  ];
};

const toHex = ([L, a, b]) => {
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  return '#' + [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ].map(v => Math.round(255 * Math.min(1, Math.max(0, gam(v)))).toString(16).padStart(2, '0')).join('');
};

/** Blend two hex colors. t = 0 gives a, t = 1 gives b. */
export const mix = (a, b, t) => {
  const [p, q] = [toLab(a), toLab(b)];
  return toHex(p.map((v, i) => v + (q[i] - v) * t));
};

/** Read a color off a list of [position, color] stops. */
export const ramp = (stops, t) => {
  const i = stops.findIndex(([p]) => p >= t);
  if (i <= 0) return i === 0 ? stops[0][1] : stops.at(-1)[1];
  const [[p0, c0], [p1, c1]] = [stops[i - 1], stops[i]];
  return mix(c0, c1, (t - p0) / (p1 - p0));
};
