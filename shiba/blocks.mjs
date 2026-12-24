// A tiny 3D renderer: models made of colored cubes go in, flat SVG shapes come out.
// Light, soft shadow and corner shading are worked out here once, so the picture itself stays cheap to show.

const lin = c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const gam = c => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);
const rgb = hex => [1, 3, 5].map(i => lin(parseInt(hex.slice(i, i + 2), 16) / 255));
const hexOf = c => '#' + c.map(v => Math.round(255 * Math.min(1, Math.max(0, gam(v)))).toString(16).padStart(2, '0')).join('');

export class Blocks {
  constructor(w, d, h) { Object.assign(this, { w, d, h, cells: new Array(w * d * h).fill(null) }); }
  get(x, y, z) { return x < 0 || y < 0 || z < 0 || x >= this.w || y >= this.d || z >= this.h ? null : this.cells[x + this.w * (y + this.d * z)]; }
  set(x, y, z, c) { if (x >= 0 && y >= 0 && z >= 0 && x < this.w && y < this.d && z < this.h) this.cells[x + this.w * (y + this.d * z)] = c; return this; }
  each(fn) { for (let z = 0; z < this.h; z++) for (let y = 0; y < this.d; y++) for (let x = 0; x < this.w; x++) fn(x, y, z, this.get(x, y, z)); return this; }
  /** Fill a box. Each range is [first, last]. */
  fill(xs, ys, zs, c) { for (let x = xs[0]; x <= xs[1]; x++) for (let y = ys[0]; y <= ys[1]; y++) for (let z = zs[0]; z <= zs[1]; z++) this.set(x, y, z, c); return this; }
  /** Set every cell for which pick returns a color. Return null to carve, undefined to leave alone. */
  paint(pick) { return this.each((x, y, z, c) => { const v = pick(x, y, z, c); if (v !== undefined) this.set(x, y, z, v); }); }
}

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = v => { const k = 1 / Math.hypot(...v); return v.map(c => c * k); };
const mul = (A, B) => A.map(r => [0, 1, 2].map(j => r[0] * B[0][j] + r[1] * B[1][j] + r[2] * B[2][j]));
const apply = (M, v) => M.map(r => dot(r, v));
const flip = M => [0, 1, 2].map(i => M.map(r => r[i]));
const rad = d => (d * Math.PI) / 180;

/** yaw turns left and right, nod tips forward and back, tilt leans sideways. Degrees. */
export const turn = ({ yaw = 0, nod = 0, tilt = 0 } = {}) => {
  const [a, b, c] = [yaw, nod, tilt].map(rad);
  const Z = [[Math.cos(a), -Math.sin(a), 0], [Math.sin(a), Math.cos(a), 0], [0, 0, 1]];
  const X = [[1, 0, 0], [0, Math.cos(b), -Math.sin(b)], [0, Math.sin(b), Math.cos(b)]];
  const Y = [[Math.cos(c), 0, Math.sin(c)], [0, 1, 0], [-Math.sin(c), 0, Math.cos(c)]];
  return mul(Z, mul(X, Y));
};

// Six faces: outward direction plus the two directions that span the face.
const FACES = [
  [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 1, 0], [0, 0, 1]],
  [[0, 1, 0], [1, 0, 0], [0, 0, 1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
  [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [1, 0, 0], [0, 1, 0]],
];

// Evenly spread directions over a half sphere.
const DOME = Array.from({ length: 40 }, (_, i) => { const z = Math.sqrt((i + 0.5) / 40), r = Math.sqrt(1 - z * z), t = i * 2.399963; return [r * Math.cos(t), r * Math.sin(t), z]; });

// Right, down and away, as seen by someone looking down at the given pitch.
const viewer = ({ pitch }) => { const p = rad(pitch); return [[1, 0, 0], [0, -Math.sin(p), -Math.cos(p)], [0, Math.cos(p), -Math.sin(p)]]; };
/** Where a block of a turned model ends up in the picture. */
export const place = ({ size, spin = turn(), pivot, light }) => {
  const V = mul(viewer(light), spin);
  return q => { const r = apply(V, q.map((v, i) => v - pivot[i])); return [r[0] * size, r[1] * size]; };
};
const SOFT = 9; // rays per shadow

/**
 * Draw a model so that its `pivot` block lands on 0,0.
 * light = { pitch, sun: [x, y, z], key, keyPower, sky, skyPower, bounce, bouncePower, corner }, where pitch is how far we look down.
 * shades is how many steps the shading gets, reach how far corners darken, cut the lowest line worth drawing.
 * only(x, y, z) picks which blocks to draw. The others still cast shadows and hide what is behind them.
 */
export function draw(m, { size, spin = turn(), pivot = [m.w / 2, m.d / 2, 0], light, shades = 6, reach = 7, cut = Infinity, only }) {
  const at = place({ size, spin, pivot, light });
  const back = flip(spin);
  const away = apply(back, viewer(light)[2]);
  const sun = apply(back, unit(light.sun));
  const up = apply(back, [0, 0, 1]);
  const [key, sky, bounce] = [rgb(light.key), rgb(light.sky), rgb(light.bounce)];

  // Walk a ray through the grid. True if it hits a block between near and far.
  const blocked = (o, dir, near, far) => {
    let [x, y, z] = o.map(Math.floor);
    const step = dir.map(Math.sign), gap = dir.map(v => (v ? Math.abs(1 / v) : Infinity));
    const next = dir.map((v, i) => (v > 0 ? (Math.floor(o[i]) + 1 - o[i]) * gap[i] : v < 0 ? (o[i] - Math.floor(o[i])) * gap[i] : Infinity));
    for (let t = 0; t < far;) {
      if (next[0] <= next[1] && next[0] <= next[2]) { t = next[0]; next[0] += gap[0]; x += step[0]; }
      else if (next[1] <= next[2]) { t = next[1]; next[1] += gap[1]; y += step[1]; }
      else { t = next[2]; next[2] += gap[2]; z += step[2]; }
      if (t > near && t < far && m.get(x, y, z)) return true;
      if (x < -1 || y < -1 || z < -1 || x > m.w || y > m.d || z > m.h) return false;
    }
    return false;
  };

  const looks = FACES.map(([n, u, v]) => ({ n, u, v, open: -dot(n, away) })).filter(f => f.open > 0.02);
  // A few rays toward the sun, slightly spread, so shadows get soft edges.
  const side = unit(Math.abs(sun[2]) < 0.9 ? [sun[1], -sun[0], 0] : [1, 0, 0]);
  const rise = [sun[1] * side[2] - sun[2] * side[1], sun[2] * side[0] - sun[0] * side[2], sun[0] * side[1] - sun[1] * side[0]];
  const cone = Array.from({ length: SOFT }, (_, i) => {
    const r = 0.2 * Math.sqrt(i / SOFT), t = i * 2.399963;
    return unit(sun.map((s, k) => s + r * (Math.cos(t) * side[k] + Math.sin(t) * rise[k])));
  });

  const faces = [];
  const run = (len, dir) => Array.from({ length: len }, (_, i) => (dir > 0 ? len - 1 - i : i)); // far to near
  for (const z of run(m.h, away[2])) for (const y of run(m.d, away[1])) for (const x of run(m.w, away[0])) {
    const paint = m.get(x, y, z);
    if (!paint || (only && !only(x, y, z))) continue;
    for (const { n, u, v } of looks) {
      if (m.get(x + n[0], y + n[1], z + n[2])) continue;
      const o = [0, 1, 2].map(i => [x, y, z][i] + Math.max(0, n[i]));
      const spot = (a, b, lift = 0.01) => o.map((c, i) => c + a * u[i] + b * v[i] + lift * n[i]);
      let seen = false;
      for (let i = 0; i < 16 && !seen; i++) seen = !blocked(spot(0.08 + 0.28 * (i % 4), 0.08 + 0.28 * (i >> 2)), away.map(c => -c), 0, 99);
      if (!seen || Math.min(at(spot(0, 0))[1], at(spot(1, 1))[1]) > cut) continue;
      const mid = spot(0.5, 0.5);
      const color = typeof paint === 'function' ? paint(n) : paint;
      const facing = Math.max(0, dot(n, sun));
      const lit = facing ? Math.round(shades / 2 * cone.filter(c => !blocked(mid, c, 1.2, 60)).length / SOFT) / (shades / 2) : 0;
      const open = DOME.filter(([a, b, c]) => !blocked(mid, [0, 1, 2].map(i => a * u[i] + b * v[i] + c * n[i]), 0, reach)).length / DOME.length;
      const nook = Math.max(0.3, Math.round(shades * open ** light.corner) / shades); // never quite black
      const over = 0.5 + 0.5 * dot(n, up);
      const ink = hexOf(rgb(color).map((c, i) => c * (key[i] * light.keyPower * facing * lit + sky[i] * light.skyPower * nook * (0.45 + 0.55 * over) + bounce[i] * light.bouncePower * nook * (1 - over))));
      const q = [spot(0, 0, 0), spot(1, 0, 0), spot(1, 1, 0), spot(0, 1, 0)].map(at);
      const xs = q.map(c => c[0]), ys = q.map(c => c[1]);
      faces.push({ ink, q, n, u, v, o, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] });
    }
  }
  return stack(faces, at).map(([color, d]) => `<path fill="${color}" d="${d}"/>`).join('');
}

const crosses = (a, b) => {
  const e = 0.01;
  if (a.box[0] >= b.box[2] - e || b.box[0] >= a.box[2] - e || a.box[1] >= b.box[3] - e || b.box[1] >= a.box[3] - e) return false;
  for (const { q } of [a, b]) for (const [i, j] of [[0, 1], [1, 2]]) {
    const nx = q[j][1] - q[i][1], ny = q[i][0] - q[j][0], k = Math.hypot(nx, ny);
    const pa = a.q.map(c => (c[0] * nx + c[1] * ny) / k), pb = b.q.map(c => (c[0] * nx + c[1] * ny) / k);
    if (Math.max(...pa) <= Math.min(...pb) + e || Math.max(...pb) <= Math.min(...pa) + e) return false;
  }
  return true;
};

/** Collect faces of one color into one shape, as long as nothing drawn in between would end up on the wrong side. */
function stack(faces, at) {
  const layers = [];
  for (const f of faces) {
    let home = null;
    for (let i = layers.length - 1; i >= 0; i--) {
      if (layers[i].ink === f.ink) { home = layers[i]; break; }
      if (layers[i].list.some(b => crosses(f, b))) break;
    }
    if (home) home.list.push(f); else layers.push({ ink: f.ink, list: [f] });
  }
  return layers.map(({ ink, list }) => [ink, join(list, at)]);
}

// Every shape is a hair bigger than it should be, so no gaps show between neighbors.
// An outline would do the same, but browsers redraw outlines slowly.
const HAIR = 0.25;
/** How far to push out the sides facing along o→a, in blocks, to move them HAIR pixels. b is the other corner. */
const grow = (o, a, b) => {
  const [ax, ay, bx, by] = [a[0] - o[0], a[1] - o[1], b[0] - o[0], b[1] - o[1]];
  return Math.min(HAIR * Math.hypot(bx, by) / Math.abs(ax * by - ay * bx), 2 * HAIR / Math.hypot(ax, ay));
};
const r1 = v => +v.toFixed(1);
const num = list => list.map(r1).join(' ').replace(/ -/g, '-');
/** Neighboring squares on the same plane become one rectangle. */
function join(list, at) {
  const planes = new Map();
  for (const f of list) {
    const k = f.n.join() + '|' + dot(f.o, f.n);
    if (!planes.has(k)) planes.set(k, { f, cells: new Map() });
    planes.get(k).cells.set(dot(f.o, f.u) + ',' + dot(f.o, f.v), [dot(f.o, f.u), dot(f.o, f.v)]);
  }
  let d = '';
  for (const { f, cells } of planes.values()) {
    const base = f.o.map((c, i) => c * Math.abs(f.n[i]));
    for (const [a, b] of [...cells.values()].sort((p, q) => p[1] - q[1] || p[0] - q[0])) {
      if (!cells.has(a + ',' + b)) continue;
      let w = 1, h = 1;
      while (cells.has(a + w + ',' + b)) w++;
      const row = r => Array.from({ length: w }, (_, i) => cells.has(a + i + ',' + r)).every(Boolean);
      while (row(b + h)) h++;
      for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) cells.delete(a + i + ',' + (b + j));
      const c = (i, j) => at(base.map((v, k) => v + (a + i) * f.u[k] + (b + j) * f.v[k]));
      const [A, B] = [grow(c(0, 0), c(1, 0), c(0, 1)), grow(c(0, 0), c(0, 1), c(1, 0))];
      const q = [c(-A, -B), c(w + A, -B), c(w + A, h + B), c(-A, h + B)].map(p => p.map(r1));
      if ((q[1][0] - q[0][0]) * (q[3][1] - q[0][1]) < (q[1][1] - q[0][1]) * (q[3][0] - q[0][0])) q.reverse(); // all the same way around, so overlaps never cancel out
      d += `M${num(q[0])}l${num([1, 2, 3].flatMap(i => [q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]]))}z`;
    }
  }
  return d;
}
