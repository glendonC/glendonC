"""Salidium: a cave inside the mountain, full of crystals, with stone arches that let the light in.
The hall and the roof are strips that repeat every LONG units. Usage: cave.py folder scale samples [hall] [roof]"""
from ground import *
HALL, ROOF = (0, 0, LONG, 300), (0, 0, LONG, 130)                       # left, bottom, width, height
ARCHES = [(215, 58, 172, 0), (565, 88, 214, 5), (890, 46, 120, 0), (1060, 62, 160, 0)]      # middle, half width, height, and how wide the crack above it is
wrapx = lambda d: (d + LONG / 2) % LONG - LONG / 2

def crystal_paint(name, glow):
    m = paint_material(name, .16, .3, emit=glow); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = .6; p.inputs['Coat Weight'].default_value = .5; p.inputs['Coat Roughness'].default_value = .08; return m

TINTS = dict(ice=('#2a9fc4', '#8be6f2', '#f2feff'), teal=('#118f97', '#4fdccb', '#d9fff2'), gold=('#d9791a', '#ffb63a', '#fff2bd'))

def rods(name, items, material, v=2.7, turn=0.0):
    """Six-sided crystals. Each is (start, direction, length, half width, tint). Returns the object, standing at 0, 0, 0."""
    pts = np.array([p for o, d, long, r, _ in items for p in (np.array(o) - r * 1.3, np.array(o) + r * 1.3, np.array(o) + np.array(d) * long - r, np.array(o) + np.array(d) * long + r)])
    (x0, y0, z0), (x1, y1, z1) = pts.min(0), pts.max(0); i0, j0, X, Y = lattice(x0, x1, y0, y1, v); k0 = math.floor(z0 / v); n = math.ceil(z1 / v) - k0 + 1; Z = ((np.arange(n) + k0 + .5) * v)[None, None, :]
    occ = np.zeros(X.shape + (n,), bool); top = np.zeros(occ.shape + (3,), np.float32); side = top.copy(); X, Y = X[..., None], Y[..., None]
    for o, d, long, r, tint in items:
        d = np.array(d) / np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a = a / np.linalg.norm(a); b = np.cross(d, a)
        px, py, pz = X - o[0], Y - o[1], Z - o[2]; t = px * d[0] + py * d[1] + pz * d[2]; u = px * a[0] + py * a[1] + pz * a[2]; w = px * b[0] + py * b[1] + pz * b[2]
        edge = np.maximum(np.abs(u), np.maximum(np.abs(.5 * u + .866 * w), np.abs(.5 * u - .866 * w))); inside = (t > -r) & (t < long) & (edge < r * np.clip((long - t) / (r * 2.4), .05, 1))
        c0, c1, c2 = (lin(h) for h in TINTS[tint]); s = np.clip(t / long, 0, 1)[inside][:, None]; col = np.where(s < .55, c0 + (c1 - c0) * s / .55, c1 + (c2 - c1) * (s - .55) / .45); lit = np.where((w[inside] > 0)[:, None], 1.0, .86)
        occ |= inside; top[inside] = col * 1.05; side[inside] = col * lit
    m = terrain(name, occ, top, side, i0, j0, material, v); m.location.z = k0 * v; m.rotation_euler[2] = turn; return m

def cluster(seed, count, big, tint, spread=.75):
    rng = np.random.default_rng(seed); out = []
    for n in range(count):
        lean, ang = (rng.uniform(0, .12), 0) if n == 0 else (.2 + spread * n / count, 2.4 * n + rng.uniform(-.35, .35)); d = (math.sin(lean) * math.cos(ang), math.sin(lean) * math.sin(ang) * .7, math.cos(lean))
        out.append(((d[0] * big * .1, d[1] * big * .1, -2), d, big * (1 if n == 0 else rng.uniform(.4, .78)), big * (.12 if n == 0 else rng.uniform(.07, .1)), tint if rng.random() < .85 else 'ice'))
    return out

def spread(o, xs):
    """Copies near both ends, so the strip can repeat."""
    for x in xs:
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location.x += x

def hall():
    v = V; i0, j0, X, Y = lattice(-150, LONG + 150, -70, 170, v); n = int(310 / v); Z = ((np.arange(n) + .5) * v)[None, None, :].astype(np.float32); x, y = X[..., None].astype(np.float32), Y[..., None].astype(np.float32)
    f = lambda cell, seed, cy: (noise(x, Z, cell, seed, cy) - .5).astype(np.float32)
    wall = 78 + 84 * f(210, 41, 130) + 40 * f(80, 42, 60) + 18 * f(30, 43, 24) - 120 * np.clip((Z - 160) / 140, 0, 1) ** 1.8 - 50 * np.clip((36 - Z) / 36, 0, 1) ** 1.4
    occ = y > wall
    for cx, w, h, slit in ARCHES:
        d = np.abs(wrapx(x - cx + 16 * f(60, 44, 50))); t = np.clip((Z - .4 * h) / (.6 * h), 0, 1); flare = np.clip((130 - y) * .28, 0, 60)
        occ &= ~((d < w * np.sqrt(np.clip(1 - t ** 1.8, 0, 1)) + flare * (1 - .5 * t)) & (Z < h + flare * .5) & (Z > 5))
        if slit: occ &= ~(d < slit * np.clip(1.6 - (Z - h) / 90, .3, 1) + flare * .15)
    a, b, c, light = (lin(h) for h in ('#3d7d9c', '#2b6386', '#5fa3b6', '#9ad6dc')); inside = (X > -140) & (X < LONG + 140) & (Y < 172); occ &= inside[..., None]
    def paint(i, j, k, up):
        px, pz = X[i, j], (k + .5) * v; n1, n2, n3 = (noise(px, pz, *q)[:, None] for q in ((70, 45, 26), (24, 46, 9), (9, 47, 7))); col = ((a * n1 + b * (1 - n1)) * (1 - .35 * n2) + c * .35 * n2) * (.86 + .28 * n3); return col * .5 + light * .5 if up else col
    shell('hall', occ, paint, i0, j0, hazy('hall', '#16406f' if NIGHT else '#c9f4f2', 20, 190, .72, .5, 40), v)
    ice, gold = crystal_paint('ice', 1.5 if NIGHT else .22), crystal_paint('gold', 1.7 if NIGHT else .25); k = 0
    for cx, cy, cz, big, count, tint, up in [(60, 18, 0, 92, 7, 'ice', 1), (365, 6, 0, 118, 8, 'teal', 1), (432, 20, 0, 52, 5, 'gold', 1), (716, 14, 0, 104, 8, 'ice', 1), (800, 0, 0, 58, 6, 'teal', 1), (975, 10, 0, 74, 6, 'gold', 1), (1150, 2, 0, 84, 7, 'teal', 1),
                                         (330, 12, 262, 78, 7, 'ice', -1), (735, 14, 270, 92, 7, 'teal', -1), (985, 10, 262, 66, 6, 'ice', -1), (95, 16, 268, 60, 6, 'teal', -1)]:
        k += 1; o = rods(f'c{k}', cluster(k + 3, count, big, tint), gold if tint == 'gold' else ice, 2.7); o.location = (cx, cy, cz)
        if up < 0: o.rotation_euler = (math.pi, 0, k)
        spread(o, [LONG] if cx < 150 else [-LONG] if cx > LONG - 150 else [])
    for (x0, y0, z0), (x1, y1, z1), r, tint in [((300, 30, -8), (500, 12, 282), 11, 'ice'), ((840, 34, -8), (690, 10, 285), 13, 'ice'), ((1010, 26, -8), (1130, 14, 280), 9, 'teal'), ((20, 30, 120), (150, 18, 285), 8, 'ice')]:
        d = np.array((x1 - x0, y1 - y0, z1 - z0), float); k += 1; rods(f'beam{k}', [((x0, y0, z0), d, float(np.linalg.norm(d)) + 60, r, tint)], ice, 2.9)

def roof():
    v = V; i0, j0, X, Y = lattice(-150, LONG + 150, -20, 60, v); n = int(150 / v); Z = ((np.arange(n) + .5) * v)[None, None, :]
    c = 74 + 46 * (noise(X, Y, 200, 71) - .5) + 26 * (noise(X, Y, 60, 72) - .5) + 10 * (noise(X, Y, 18, 73) - .5); rng = np.random.default_rng(4)
    for _ in range(46):
        px, py, w, h = rng.uniform(0, LONG), rng.uniform(-14, 40), rng.uniform(7, 17), rng.uniform(14, 52); r = np.hypot(wrapx(X - px), Y - py) / w; c = np.minimum(c, np.where(r < 1, c - h * np.clip(1 - r, 0, 1) ** .9, 999))
    occ = (Z > c[..., None]) & ((X > -140) & (X < LONG + 140) & (Y < 62) & (Y > -22))[..., None]; a, b = lin('#27587a'), lin('#1c4261')
    def paint(i, j, k, up):
        px, pz = X[i, j], (k + .5) * v; t = noise(px, pz, 40, 74, 16)[:, None]; return (a * t + b * (1 - t)) * (.85 + .3 * noise(px, pz, 9, 75, 7)[:, None]) * (1.15 if up else 1)
    shell('roof', occ, paint, i0, j0, paint_material('roof', .9, 0), v)

if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    for job in sys.argv[4:] or ['hall', 'roof']:
        t0 = time.time(); reset()
        if NIGHT: world([(0, '#1a3f70'), (.5, '#0f2750'), (1, '#0a1a3a')], .5); sun((-.4, -.8, .6), '#7fa8ff', .35, 30)
        else: world([(0, '#d6fbf8'), (.4, '#9fe2ee'), (1, '#62b6da')], .62); sun((-.45, -.75, .7), '#f0fdff', 1.25, 25); sun((.25, .8, .6), '#fff0c8', 3.2, 6)
        dict(hall=hall, roof=roof)[job](); import resource; print('built', job, round(time.time() - t0, 1), 's, memory', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'MB,', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'sides'); camera(*dict(hall=HALL, roof=ROOF)[job], q); shoot(f'{path}/{job}.png', spp); print('took', round(time.time() - t0, 1))
