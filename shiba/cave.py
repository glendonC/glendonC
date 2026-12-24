"""Salidium: deep inside the mountain, a stone gate with light behind it, and crystals all around still water.
One picture that stands behind the shiba, from the waterline up, and a strip of small islands that drifts past in front of it.
Usage: cave.py out.png scale samples [wide|tall|isles]   Next to a view it writes a .json that says where the tips of its big crystals are."""
import json
from ground import *

# size of the picture; the gate: middle, half width inside, thickness of a leg, height of a leg, height of the point inside, height outside
VIEWS = {
  'wide': dict(size=(846, 264), gate=(668, 98, 40, 142, 190, 236),
               bunches=[(506, 124, 15, 'teal', -6), (452, 78, 11, 'ice', 6), (420, 44, 8, 'gold', -16), (364, 62, 10, 'teal', 4), (318, 94, 13, 'ice', 0), (276, 46, 8, 'gold', -12), (548, 46, 8, 'ice', -26), (822, 126, 15, 'ice', -4), (790, 50, 9, 'gold', -24),
                        (60, 96, 13, 'ice', 4), (128, 58, 9, 'teal', -8), (6, 60, 8, 'gold', -8), (214, 66, 10, 'teal', 6)],
               hang=[(366, 266, 66, 9, 'teal'), (322, 262, 42, 7, 'ice'), (406, 268, 38, 6, 'dark'), (274, 268, 34, 6, 'dark'), (828, 262, 74, 9, 'teal'), (792, 268, 42, 7, 'dark'), (520, 270, 34, 6, 'dark')]),
  'tall': dict(size=(470, 316), gate=(338, 88, 36, 150, 200, 246),
               bunches=[(196, 112, 14, 'teal', -4), (150, 66, 10, 'ice', 6), (118, 42, 8, 'gold', -14), (452, 96, 12, 'ice', -2), (34, 88, 12, 'ice', 4), (84, 54, 9, 'teal', -6), (2, 54, 8, 'gold', -10), (230, 40, 7, 'ice', -26), (438, 44, 8, 'gold', -26)],
               hang=[(440, 312, 70, 9, 'teal'), (400, 318, 44, 7, 'dark'), (300, 322, 46, 7, 'ice'), (328, 322, 34, 6, 'dark')]) }
ISLES = (0, -14, LONG, 96)              # left, bottom, width, height of the strip of islands: where each stands, how wide its rock is, and its crystals
GROUPS = [(96, 36, 70, 11, 'teal'), (262, 24, 46, 8, 'gold'), (420, 34, 60, 10, 'ice'), (668, 40, 74, 12, 'ice'), (752, 20, 36, 7, 'gold'), (930, 32, 58, 10, 'teal'), (1086, 26, 48, 8, 'ice')]

DAY = dict(rock=('#1f9ec0', '#12789c', '#45c2d2', '#98f0ee'), haze='#a4f0ee', lamp='#fff0cc', power=1.7e6, sky=.65, sun=1.1)

def crystal_paint(name, glow):
    m = paint_material(name, .2, 0, emit=glow); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = .6; p.inputs['Coat Weight'].default_value = .4; p.inputs['Coat Roughness'].default_value = .1; return m

TINTS = dict(ice=('#1c86b0', '#7fdff0', '#f4feff'), teal=('#0d7a86', '#3fcfc0', '#d6fff0'), gold=('#c9660f', '#ffad2e', '#fff3c4'), dark=('#123c58', '#1d6480', '#3a9fb4'))

def rods(name, items, material, v=2.9):
    """Six-sided crystals, all in one mesh. Each is (start, direction, length, half width, tint)."""
    items = [(np.array(o, float), np.array(d, float) / np.linalg.norm(d), long, r, tint) for o, d, long, r, tint in items]; q = v / math.sqrt(2)
    ends = np.array([p for o, d, long, r, _ in items for p in (o - r * 1.4, o + r * 1.4, o + d * long - r, o + d * long + r)]); (x0, y0, z0), (x1, y1, z1) = ends.min(0), ends.max(0)
    i0, j0, X, Y = lattice(x0, x1, y0, y1, v); k0 = math.floor(z0 / v); n = math.ceil(z1 / v) - k0 + 1; occ = np.zeros(X.shape + (n,), bool); color = np.zeros(occ.shape + (3,), np.float32)
    for o, d, long, r, tint in items:
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); e = o + d * long; lo, hi = np.minimum(o, e) - r * 1.3, np.maximum(o, e) + r * 1.3
        si = slice(max(0, int((lo[0] + lo[1]) / q / 2) - i0 - 1), int((hi[0] + hi[1]) / q / 2) - i0 + 2); sj = slice(max(0, int((lo[1] - hi[0]) / q / 2) - j0 - 1), int((hi[1] - lo[0]) / q / 2) - j0 + 2); sk = slice(max(0, int(lo[2] // v) - k0), int(hi[2] // v) - k0 + 2)
        x, y = X[si, sj][..., None] - o[0], Y[si, sj][..., None] - o[1]; z = ((np.arange(n)[sk] + k0 + .5) * v)[None, None, :] - o[2]
        t = x * d[0] + y * d[1] + z * d[2]; u = x * a[0] + y * a[1] + z * a[2]; w = x * b[0] + y * b[1] + z * b[2]; edge = np.maximum(np.abs(u), np.maximum(np.abs(.5 * u + .866 * w), np.abs(.5 * u - .866 * w)))
        inside = (t > -r) & (t < long) & (edge < r * np.clip((long - t) / (r * 2.6), .05, 1)); c0, c1, c2 = (lin(h) for h in TINTS[tint]); s = np.clip(t / long, 0, 1)[..., None]
        col = np.where(s < .6, c0 + (c1 - c0) * s / .6, c1 + (c2 - c1) * (s - .6) / .4) * np.where(u > 0, 1.0, .8)[..., None]; occ[si, sj, sk] |= inside; color[si, sj, sk][inside] = col[inside]
    m = shell(name, occ, lambda i, j, k, up: color[i, j, k] * (1.12 if up else 1), i0, j0, material, v); m.location.z = k0 * v; return m

def bunch(rng, x, y, z, big, count, tint, down=False, wide=.95):
    """A bunch of crystals that fans out. The tallest one stands in the middle."""
    out = []
    for n in range(count):
        s = 0 if n == 0 else rng.uniform(-1, 1); lean = s * wide * rng.uniform(.55, 1); long = big * (1 if n == 0 else (1 - .62 * abs(s)) * rng.uniform(.5, .92)); r = max(3.2, long * rng.uniform(.085, .12))
        out.append(((x + s * big * .34, y + rng.uniform(-8, 8), z), (math.sin(lean), rng.uniform(-.25, .1), -math.cos(lean) if down else math.cos(lean)), long, r, tint if rng.random() < .86 else 'ice'))
    return out

def gate(at, k, far, colors, haze, turn=24):
    """Two halves of an arch that don't quite touch, so light falls through between them. k: size, far: how far behind the first one."""
    x, inside, leg, foot, point, outside = at; v = 4.0; b = Blocks(); w = round((inside + leg) * k / v); half, deep, gap = inside * k / v, max(3, round(30 * k / v)), 1.4 * k + .3; rng = np.random.default_rng(int(k * 100)); a, c, rim = colors; t = math.radians(turn)
    for i in range(-w, w):
        d = abs(i + .5)
        for z in range(round(outside * k / v)):
            h = z * v / k; hole = d < half * (1 if h < foot else max(0, 1 - (h - foot) / (point - foot))); shoulder = foot * 1.0
            body = d < w * (1 if h < shoulder else max(0, 1 - ((h - shoulder) / (outside - shoulder)) ** 1.35))
            if hole or not body or d < gap: continue
            joint = z % 7 == 0 or (h < foot and (round(d) + (3 if z // 7 % 2 else 0)) % 9 == 0); lit = d - half * (1 if h < foot else max(0, 1 - (h - foot) / (point - foot))) < 1.6 or d < gap + 1.2; tone = rng.random() ** 3
            for y in range(deep): b.set(i, y, z, rim if lit and y < 2 else c if joint or tone > .93 else a)
    o = solid('gate', b, hazy('gate', haze, 60, 480, .92), (0, 0, 0), v, grain=.05); o.rotation_euler[2] = t; o.location = (x - .1 * far, far, 0); return o

def rock(view, colors, haze, turn=24):
    """The cave around the gate, in big cubes and small ones. It comes toward us at the sides and at the top."""
    (wide, high), (gx, inside, leg, foot, point, outside) = view['size'], view['gate']; v = 4.4; q = v / math.sqrt(2); i0, j0, X, Y = lattice(-40, wide + 40, -90, 190, v); n = int((high + 60) / v); t = math.radians(turn)
    def lump(m, seed):                              # one size of cubes: is each one solid, and which shade does it have
        I, J, K = (np.arange(c) + o for c, o in ((X.shape[0], i0), (X.shape[1], j0), (n, 0))); ci, cj, ck = I // m, J // m, K // m; ui, uj, uk = (np.arange(c.min(), c.max() + 1) for c in (ci, cj, ck)); rng = np.random.default_rng(seed)
        x = ((ui[:, None] - uj[None, :]) * m * q)[..., None]; y = ((ui[:, None] + uj[None, :] + 1) * m * q)[..., None]; z = ((uk + .5) * m * v)[None, None, :]; shape = (len(ui), len(uj), len(uk)); shade = rng.random(shape)
        far = np.clip((np.abs(x - gx) - inside - leg) / 260, 0, 1); up = np.clip((z - outside * .72) / (high - outside * .72 + 30), 0, 1)
        wall = 96 - 128 * far ** .75 - 100 * up ** 1.4 + 74 * (noise(x, z, 130, 41, 110) - .5) + 30 * (rng.random(shape) - .5) - 44 * np.clip((30 - z) / 30, 0, 1); pick = np.ix_(ci - ui[0], cj - uj[0], ck - uk[0]); return np.broadcast_to(y > wall, shape)[pick], shade[pick], pick, shape
    big, tone, pick, shape = lump(6, 3); small, tone2, *_ = lump(3, 4); split = (np.random.default_rng(5).random(shape) < .5)[pick]; occ = np.where(split, small, big); tone = np.where(split, tone2, tone); Z = ((np.arange(n) + .5) * v)[None, None, :]
    # the opening. For every block: where does our line of sight through it cross the front of the gate? That way no light leaks past the gate's edges.
    deep = (-(X - gx) * math.sin(t) + Y * math.cos(t))[..., None]; aside = (np.abs(X - gx) / math.cos(t))[..., None]; h = Z + math.tan(math.radians(PITCH)) * (Y - (X - gx) * math.tan(t))[..., None]
    arch = np.where(h < foot, 1, np.clip(1 - np.clip((h - foot) / (outside - foot), 0, 1) ** 1.35, 0, 1))
    occ &= ~((deep > -4) & ((aside < (inside + leg * .5) * arch) | (aside < 8)) & (h < outside * .985)); occ &= ~((deep <= -4) & (aside < (inside + leg + 4) * arch) & (h < outside + 2))
    occ &= ((X > -36) & (X < wide + 36))[..., None]; a, b, c, light = (lin(h) for h in colors)
    def paint(i, j, k, top):
        px, pz = X[i, j], (k + .5) * v; f = tone[i, j, k][:, None]; g = noise(px, pz, 120, 45, 60)[:, None]; col = (a * f + b * (1 - f)) * (.94 + .12 * noise(px, pz, 7, 47, 6)[:, None]) + c * .3 * np.clip(g - .4, 0, 1); return col * .55 + light * .45 if top else col
    shell('rock', occ, paint, i0, j0, hazy('rock', haze, 60, 420, .5, .2, 26), v)

def lamp(at, light, power, size=40):
    """A soft light that shines every way."""
    d = bpy.data.lights.new('lamp', 'POINT'); d.energy = power; d.color = lin(light); d.shadow_soft_size = size; o = bpy.data.objects.new('lamp', d); o.location = at; bpy.context.scene.collection.objects.link(o); return o

def glow(gx, light, power, y=-170, z=100, size=150):
    d = bpy.data.lights.new('glow', 'AREA'); d.energy = power; d.color = lin(light); d.shape = 'DISK'; d.size = size; o = bpy.data.objects.new('glow', d); o.location = (gx, y, z); o.rotation_euler = (math.radians(90), 0, 0); bpy.context.scene.collection.objects.link(o); return o

def backdrop(at, core, edge, power, size):
    """The light at the end: bright in the middle, softer around it."""
    m = bpy.data.materials.new('light'); m.use_nodes = True; t = m.node_tree; new, L = t.nodes.new, t.links.new; e, g, d, r, mix = new('ShaderNodeEmission'), new('ShaderNodeNewGeometry'), new('ShaderNodeVectorMath'), new('ShaderNodeMapRange'), new('ShaderNodeMix'); mix.data_type = 'RGBA'; d.operation = 'DISTANCE'
    flat = new('ShaderNodeVectorMath'); flat.operation = 'MULTIPLY'; flat.inputs[1].default_value = (1, 1, 2); L(g.outputs['Position'], flat.inputs[0]); L(flat.outputs[0], d.inputs[0]); d.inputs[1].default_value = (at[0], at[1], at[2] * 2); L(d.outputs['Value'], r.inputs['Value']); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = size * .15, size; r.interpolation_type = 'SMOOTHSTEP'; L(r.outputs[0], mix.inputs[0]); mix.inputs[6].default_value, mix.inputs[7].default_value = (*lin(core), 1), (*lin(edge), 1)
    L(mix.outputs[2], e.inputs[0]); e.inputs[1].default_value = power; L(e.outputs[0], t.nodes['Material Output'].inputs[0]); x, y, z = at; me = bpy.data.meshes.new('light'); me.from_pydata([(x - 700, y, -300), (x + 700, y, -300), (x + 700, y, 700), (x - 700, y, 700)], [], [(0, 1, 2, 3)]); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('light', me))

def build(view):
    gx, inside = view['gate'][:2]; N = NIGHT; mist = '#3f9fc8' if N else '#fdf0cd'; t = math.radians(24)
    stone = [('#5f86ae', '#48698f', '#bfeeff'), ('#5f9cbd', '#4d88aa', '#d3f7ff'), ('#6fb4cf', '#5da3c0', '#e6fdff')] if N else [('#8fb0b6', '#7197a0', '#fff0c2'), ('#a3bfb9', '#88aaa6', '#fff4d2'), ('#c4cdb8', '#aebcaa', '#fffbe8')]
    for k, far, colors in ((1, 0, stone[0]), (.63, 170, stone[1]), (.4, 320, stone[2]), (.25, 440, stone[2])): gate(view['gate'], k, far, colors, mist)
    rock(view, ('#1c4470', '#122f55', '#27608c', '#3a7ea6') if N else DAY['rock'], '#174a78' if N else DAY['haze']); rng = np.random.default_rng(12); cold, warm = [], []
    for x, big, count, tint, y in view['bunches']: (warm if tint == 'gold' else cold).extend(bunch(rng, x, y - 20, -4, big, count, tint))
    for x in range(-10, view['size'][0] + 20, 17):
        if abs(x - gx) > view['gate'][1] * .95: cold.extend(bunch(rng, x + rng.uniform(-7, 7), rng.uniform(-46, -24), -4, rng.uniform(9, 24), 3, ['ice', 'teal', 'teal'][rng.integers(0, 3)]))
    for x, z, big, count, tint in view['hang']: cold.extend(bunch(rng, x, -40, z, big, count, tint, True, .7))
    rods('cold', cold, crystal_paint('cold', 1.1 if N else .25)); rods('warm', warm, crystal_paint('warm', 1.9 if N else .35))
    backdrop((gx - 50, 900, -46), '#f2ffff' if N else '#ffffff', mist, 1.0, 170); glow(gx, '#8fdcff' if N else '#fff0c8', 1.1e6 if N else 6e5); lamp((gx + 26, -190, 70), '#6fd0ff' if N else DAY['lamp'], 1.6e6 if N else DAY['power'], 60)
    floor = Blocks().fill((-70, 70), (0, 62), (0, 0), '#4fb2d0' if N else '#dff3ee'); o = solid('floor', floor, hazy('floor', mist, 0, 230, 1.0), (0, 0, 0), 5); o.location = (gx, -4, -3)

def isles():
    """Small rocks in the water with crystals on them. They pass between the shiba and the gate."""
    rng = np.random.default_rng(8); cold, warm, v = [], [], 4.4; q = v / math.sqrt(2); i0, j0, X, Y = lattice(0, LONG, -50, 50, v); occ = np.zeros(X.shape + (14,), bool); shade = np.zeros(occ.shape)
    for x, r, big, count, tint in GROUPS:
        for m in range(round(r / 2.6)):                # a heap of cubes, the biggest in the middle
            t = 0 if m == 0 else rng.uniform(-1, 1); cx, cy, side = x + t * r, rng.uniform(-9, 12), int(rng.integers(2, 5)); high = max(1, round((1 - abs(t)) * r / 7 + rng.uniform(0, 1.6))); i, j = round((cx + cy) / q / 2) - i0, round((cy - cx) / q / 2) - j0
            occ[i - side // 2:i - side // 2 + side, j - side // 2:j - side // 2 + side, :high] = True; shade[i - side // 2:i - side // 2 + side, j - side // 2:j - side // 2 + side, :high] = rng.random()
        (warm if tint == 'gold' else cold).extend(bunch(rng, x, -2, 6, big, count, tint)); cold.extend(bunch(rng, x + r * .8, -10, 0, big * .34, 4, 'teal')); cold.extend(bunch(rng, x - r * .85, -8, 0, big * .3, 4, 'ice'))
    a, b, light = (lin(h) for h in (('#3a78b0', '#2a5d92', '#6fbfe0') if NIGHT else ('#5cc0d2', '#3fa3bd', '#c2f6f0')))
    def paint(i, j, k, top): f = shade[i, j, k][:, None]; col = a * f + b * (1 - f); return col * .5 + light * .5 if top else col
    shell('isle', occ, paint, i0, j0, hazy('isle', '#174a78' if NIGHT else DAY['haze'], 60, 420, .5, .25, 16), v); rods('cold', cold, crystal_paint('cold', 1.1 if NIGHT else .3)); rods('warm', warm, crystal_paint('warm', 1.9 if NIGHT else .4))

if __name__ == '__main__':
    t0 = time.time(); path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'wide'; reset()
    if NIGHT: world([(0, '#2a5a94'), (.5, '#1a3f78'), (1, '#122c5c')], .7)
    else: world([(0, '#d6fbf8'), (.4, '#9fe2ee'), (1, '#62b6da')], DAY['sky']); sun((-.5, -.7, .75), '#f4fdff', DAY['sun'] if what != 'isles' else 1.5, 14)
    if what == 'isles': isles(); window = ISLES
    else:
        view = VIEWS[what]; build(view); window = (0, 0, *view['size']); c, s_ = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
        open(path.replace('.png', '.json'), 'w').write(json.dumps([[x, round((big * .93 - 4) * c + (y - 20) * s_, 1), big] for x, big, _, _, y in view['bunches'] if big > 60]))
    print('built', round(time.time() - t0, 1)); camera(*window, q); shoot(path, spp); print('took', round(time.time() - t0, 1))
