"""Salidium: a dig, deep inside the mountain. The skeleton of whoever was here before sticks out of the rock, and behind a stone
gate waits what the shiba is after. One picture that stands behind the shiba, from the waterline up, and a strip of small islands
that drifts past in front of it.
Usage: cave.py out.png scale samples [wide|tall|isles]   Next to a view it writes a .json that says where the tips of its big crystals are."""
import json
from ground import *
from fossil import bones, hollows

# size of the picture; the gate: middle, half width inside, thickness of a leg, height of a leg, height of the point inside, height outside;
# the skeleton: the back of its skull; the lantern: where it hangs or stands
VIEWS = {
  'wide': dict(size=(846, 264), gate=(668, 98, 40, 142, 190, 236), fossil=(286, 108), bone=True, lantern=(330, 196, True),
               bunches=[(506, 104, 12, 'teal', -6), (458, 60, 8, 'ice', 6), (548, 38, 6, 'ice', -26), (826, 78, 10, 'teal', -4), (796, 40, 6, 'gold', -24), (28, 36, 6, 'ice', -10)],
               hang=[(828, 262, 62, 8, 'teal'), (790, 268, 36, 6, 'teal')]),
  'tall': dict(size=(470, 316), gate=(338, 88, 36, 150, 200, 246), fossil=(108, 116), lantern=(40, 0, False),
               bunches=[(200, 84, 11, 'teal', -4), (166, 44, 7, 'ice', 6), (458, 66, 9, 'teal', -2), (230, 34, 6, 'ice', -26), (438, 40, 7, 'gold', -26)],
               hang=[(444, 312, 58, 8, 'teal'), (404, 318, 36, 6, 'teal')]) }
CELL, FLAT = 3.1, -34                    # size of the blocks of the skeleton, and how far back the wall is where it lies
ISLES = (0, -14, LONG, 96)              # left, bottom, width, height of the strip of islands: where each stands, how wide its rock is, and what is on it
GROUPS = [(96, 34, 'teal', 62, 11), (330, 30, 'shovel'), (560, 32, 'ice', 54, 9), (800, 30, 'egg'), (1010, 34, 'bones')]

DAY = dict(haze='#a4f0ee', lamp='#fff0cc', power=1.2e6, sky=.65, sun=1.1)

# the rock lies in layers: (up to this far above the spine, two shades)
LAYERS = ([(-74, '#24609a', '#1b4d82'), (-66, '#5fa0d2', '#4c8cc0'), (40, '#1b4479', '#153764'), (46, '#4f92c6', '#407fb2'), (92, '#205690', '#184578'), (99, '#4182b8', '#336ea4'), (999, '#1a4076', '#13315f')] if NIGHT else
          [(-74, '#1f93ac', '#177d96'), (-66, '#8fdcd2', '#74cbc6'), (40, '#14708f', '#0f6080'), (46, '#7cd2cd', '#61c0c0'), (92, '#1b8cab', '#147a99'), (99, '#6ac8ca', '#52b5bd'), (999, '#137291', '#0e6180')])

def fossil(view):
    """Somebody who was here before. The bones stick out of the wall a little, and the eyes and the mouth are dark."""
    b, rng = Blocks(), np.random.default_rng(4); old, worn, edge, dark = ('#ffefcb', '#d9c39a', '#e6d0a6', '#0c2145') if NIGHT else ('#fff2d4', '#ecd6aa', '#f3e0b8', '#0b4358')
    cells = bones(); rim = lambda x, z: any((x + a, z + c) not in cells for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for x, z in hollows(): b.fill((x, x), (4, 6), (z, z), dark)
    for (x, z), t in cells.items(): b.fill((x, x), (0 if rim(x, z) else -1, 6), (z, z), worn if t < .92 or rng.random() < .07 else edge if t < .95 else old)
    x, z = view['fossil']; o = solid('fossil', b, paint_material('fossil', .8, .3, emit=.05), (0, 0, 0), CELL, grain=.04); o.location = (x, FLAT - 9, z)

def lantern(at):
    """The light somebody left on for the dig. It hangs on a cord, or stands on a wooden box."""
    x, z, hangs = at; b, y = Blocks(), FLAT - 34; iron, wood = ('#33405c', '#28344e'), ('#b9794a', '#94592f')
    b.fill((-3, 3), (-3, 3), (0, 0), iron); b.fill((-3, 3), (-3, 3), (7, 7), iron); b.fill((-2, 2), (-2, 2), (8, 8), iron); b.fill((0, 0), (0, 0), (9, 90 if hangs else 11), iron)
    for i in (-3, 3):
        for j in (-3, 3): b.fill((i, i), (j, j), (1, 6), iron)
    if not hangs:
        z = 26; b.fill((-6, 6), (-5, 5), (-10, -1), wood)
        for k in (-10, -7, -4, -1): b.fill((-6, 6), (-5, -5), (k, k), ('#8a522b', '#8a522b'))
    lit = solid('flame', Blocks().fill((-2, 2), (-2, 2), (1, 6), '#ffbf57'), paint_material('flame', .9, 0, emit=1.9 if NIGHT else 1.5), (.5, .5, 0), 2.4); o = solid('lantern', b, paint_material('lantern', .6, .2), (.5, .5, 0), 2.4)
    for p in (lit, o): p.location = (x, y, z); p.rotation_euler[2] = math.radians(24)
    lamp((x, y - 18, z + 6), '#ffd9b8', 9e4 if NIGHT else 7e4, 8); bones_only = bpy.data.collections.new('bones'); bones_only.objects.link(bpy.data.objects['fossil'])
    warm = lamp((x - 40, y - 60, z - 10), '#ffcf85', 6.5e5 if NIGHT else 1.2e5, 20); warm.light_linking.receiver_collection = bones_only          # so the bones stand out from the rock

BONE = '''
.........##..
.........###.
........#####
.......######
......####.#.
.....####....
....####.....
...####......
.#.###.......
######.......
#####........
.###.........
..##.........'''.strip('\n').split('\n')

def treasure(gx, far=402):
    """What every dog is after, on a pedestal at the end of the tunnel."""
    b = Blocks(); stone, gold, rim = ('#fff0d2', '#dcc8a2'), ('#ffb52b', '#d9820f'), ('#ffd766', '#eda12a'); dark = ('#e38f14', '#c06f08'); shadow = {(i, r) for r in range(13) for i in range(13) if BONE[r][i] == '#' and (r == 12 or BONE[r + 1][i] != '#')}
    for r, z in ((8, 0), (8, 1), (6, 2), (6, 3), (5, 4)): b.fill((-r, r), (-4, 4), (z, z), stone)
    o = solid('pedestal', b, hazy('pedestal', '#ffd9a0' if NIGHT else '#fdf0cd', 60, 900, .3), (.5, .5, 0), 3); p = Blocks()
    for r, row in enumerate(BONE):
        for i, c in enumerate(row):
            if c == '#': p.fill((i - 6, i - 6), (-1, 1), (12 - r, 12 - r), (rim if r == 0 or BONE[r - 1][i] != '#' else gold) if (i, r) not in shadow else dark)
    q = solid('bone', p, paint_material('bone', .35, .25, emit=.55 if NIGHT else .3), (.5, .5, 0), 3.6)
    for m, z in ((o, -2), (q, 19)): m.location = (gx - .1 * far, far, z); m.rotation_euler[2] = math.radians(24)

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

def rock(view, haze, light, turn=24):
    """The cave around the gate, in big cubes and small ones. It comes toward us at the sides and at the top."""
    (wide, high), (gx, inside, leg, foot, point, outside), (fx, fz) = view['size'], view['gate'], view['fossil']; v = 4.4; q = v / math.sqrt(2); i0, j0, X, Y = lattice(-40, wide + 40, -90, 190, v); n = int((high + 60) / v); t = math.radians(turn)
    def lump(m, seed):                              # one size of cubes: is each one solid, and which shade does it have
        I, J, K = (np.arange(c) + o for c, o in ((X.shape[0], i0), (X.shape[1], j0), (n, 0))); ci, cj, ck = I // m, J // m, K // m; ui, uj, uk = (np.arange(c.min(), c.max() + 1) for c in (ci, cj, ck)); rng = np.random.default_rng(seed)
        x = ((ui[:, None] - uj[None, :]) * m * q)[..., None]; y = ((ui[:, None] + uj[None, :] + 1) * m * q)[..., None]; z = ((uk + .5) * m * v)[None, None, :]; shape = (len(ui), len(uj), len(uk)); shade = rng.random(shape)
        far = np.clip((np.abs(x - gx) - inside - leg) / 260, 0, 1); up = np.clip((z - outside * .72) / (high - outside * .72 + 30), 0, 1)
        wall = 96 - 128 * far ** .75 - 100 * up ** 1.4 + 74 * (noise(x, z, 130, 41, 110) - .5) + 24 * (rng.random(shape) - .5) - 44 * np.clip((30 - z) / 30, 0, 1)
        off = np.maximum(np.maximum(x - fx - 106, 0) / 26, np.maximum(np.abs(z - fz + 8) - 42, 0) / 20); calm = np.clip(1.4 - off, 0, 1); wall = wall * (1 - calm) + (FLAT + 7 * (rng.random(shape) - .5)) * calm; pick = np.ix_(ci - ui[0], cj - uj[0], ck - uk[0]); return np.broadcast_to(y > wall, shape)[pick], shade[pick], pick, shape
    big, tone, pick, shape = lump(6, 3); small, tone2, *_ = lump(3, 4); split = (np.random.default_rng(5).random(shape) < .5)[pick]; occ = np.where(split, small, big); tone = np.where(split, tone2, tone); Z = ((np.arange(n) + .5) * v)[None, None, :]
    # the opening. For every block: where does our line of sight through it cross the front of the gate? That way no light leaks past the gate's edges.
    deep = (-(X - gx) * math.sin(t) + Y * math.cos(t))[..., None]; aside = (np.abs(X - gx) / math.cos(t))[..., None]; h = Z + math.tan(math.radians(PITCH)) * (Y - (X - gx) * math.tan(t))[..., None]
    arch = np.where(h < foot, 1, np.clip(1 - np.clip((h - foot) / (outside - foot), 0, 1) ** 1.35, 0, 1))
    occ &= ~((deep > -4) & ((aside < (inside + leg * .5) * arch) | (aside < 8)) & (h < outside * .985)); occ &= ~((deep <= -4) & (aside < (inside + leg + 4) * arch) & (h < outside + 2))
    occ &= ((X > -36) & (X < wide + 36))[..., None]
    def paint(i, j, k, top):
        px, pz = X[i, j], (k + .5) * v; f = tone[i, j, k][:, None]; up = pz - fz + 22 * (noise(px, pz * 0, 240, 44) - .5) + 8 * (noise(px, pz * 0, 60, 46) - .5); col = np.zeros((len(px), 3)); low = -999
        behind = (np.clip((262 - px) / 40, 0, 1) * (up > 20))[:, None]                       # behind the name the rock stays plain and dark, so the words can be read
        for m, (to, p, q_) in enumerate(LAYERS):
            here = (up >= low) & (up < to); low = to; own = lin(p) * f + lin(q_) * (1 - f); plain = lin(LAYERS[2][1]) * f + lin(LAYERS[2][2]) * (1 - f); col[here] = (own * (1 - behind) + plain * behind)[here]
        col = col * (.94 + .12 * noise(px, pz, 7, 47, 6)[:, None]); sheen = .38 * (1 - .6 * behind); return col * (1 - sheen) + lin(light) * sheen if top else col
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
    gx, inside = view['gate'][:2]; N = NIGHT; mist = '#ffd9a0' if N else '#fdf0cd'
    stone = [('#5d7ba6', '#475f88', '#ffe3a6'), ('#8d93a8', '#767c95', '#ffe9b8'), ('#c4ae93', '#ab967e', '#fff0cc')] if N else [('#6f979f', '#55808b', '#ffedb8'), ('#8fb0ac', '#769a98', '#fff1c8'), ('#b9c6b0', '#a3b4a0', '#fff8e0')]
    for k, far, colors in ((1, 0, stone[0]), (.63, 170, stone[1]), (.42, 310, stone[2])): gate(view['gate'], k, far, colors, mist)
    if view.get('bone'): treasure(gx)
    rock(view, '#174a78' if N else DAY['haze'], '#3a7ea6' if N else '#98f0ee'); fossil(view); lantern(view['lantern']); rng = np.random.default_rng(12); cold, warm = [], []
    for x, big, count, tint, y in view['bunches']: (warm if tint == 'gold' else cold).extend(bunch(rng, x, y - 20, -4, big, count, tint))
    for x in range(-10, view['size'][0] + 20, 48):
        if abs(x - gx) > view['gate'][1] * .95: cold.extend(bunch(rng, x + rng.uniform(-14, 14), rng.uniform(-46, -24), -4, rng.uniform(8, 18), 3, ['ice', 'teal', 'teal'][rng.integers(0, 3)]))
    for x, z, big, count, tint in view['hang']: cold.extend(bunch(rng, x, -40, z, big, count, tint, True, .7))
    rods('cold', cold, crystal_paint('cold', .5 if N else .2)); rods('warm', warm, crystal_paint('warm', 1.2 if N else .32))
    backdrop((gx - 42, 900, -46), '#ffffff', mist, 1.0, 125); glow(gx, '#ffd392' if N else '#fff0c8', 1.1e6 if N else 6e5); lamp((gx + 26, -190, 70), '#9fc8ff' if N else DAY['lamp'], 1.0e6 if N else DAY['power'], 60)
    # the floor: rows of slabs that lead inside, a lighter path in the middle, and an edge of stone where the water starts
    slab, seam, path, edge = (('#c9ac86', '#a98d69', '#f0d6aa', '#7f95ba') if N else ('#d9e2d2', '#b4c8c0', '#fff6dc', '#8fb0ac')); floor, v, t = Blocks(), 4, math.radians(24); shade = np.random.default_rng(6).random((400, 400))
    for i in range(-46, 47):
        for j in range(-2, 122):
            x, y = i * v, j * v; a, c = x * math.cos(t) + y * math.sin(t) + .1 * y - y * .407, -x * math.sin(t) + y * math.cos(t); u, w = math.floor(a / 26 + .5), math.floor(c / 34); joint = abs(a / 26 + .5 - round(a / 26 + .5)) * 26 < 2 or abs(c / 34 - round(c / 34)) * 34 < 2
            floor.set(i, j, 0, edge if j < 0 else seam if joint else path if abs(u) < 1.5 else slab)
            if j < 0: floor.set(i, j, 1, edge if i % 9 else seam)
    o = solid('floor', floor, hazy('floor', '#fffdf8', 60, 470, 1.0), (0, 0, 0), v, grain=.05); o.location = (gx, 2, -v)

def prop(name, b, at, size=2.6, turn=24, lean=0):
    o = solid(name, b, paint_material(name, .8, .2, emit=.12), (.5, .5, 0), size); o.location = at; o.rotation_euler = (0, math.radians(lean), math.radians(turn))

def shovel(x):
    """A shovel stuck in the rock, and a bucket."""
    wood, steel, tin = ('#c98a55', '#a46a3a'), ('#c3d0dc', '#93a5b8'), ('#ff9a3c', '#dd7a22'); b = Blocks().fill((0, 0), (0, 0), (2, 17), wood).fill((-2, 2), (0, 0), (18, 18), wood).fill((-2, 2), (0, 0), (21, 21), wood)
    for i in (-2, 2): b.fill((i, i), (0, 0), (19, 20), wood)
    b.fill((-2, 2), (0, 0), (-4, 3), steel); prop('shovel', b, (x - 12, -6, 12), 2.5, 24, 12); b = Blocks()
    for z in range(7):
        for i in range(-4, 5):
            for j in range(-4, 5):
                r = 3 + z * .16
                if math.hypot(i, j) <= r + .3 and (z == 0 or math.hypot(i, j) > r - .9): b.set(i, j, z, ('#fff1d8', '#e2cfae') if z == 5 else tin)
    prop('bucket', b, (x + 14, -14, 11), 2.6)

def egg(x):
    """Whose is this?"""
    b, rng = Blocks(), np.random.default_rng(3); shell_, spot = ('#fff4dd', '#e6d3b0'), ('#57c4b6', '#38a295'); dots = [(a, h, r) for a, h, r in ((-2.5, .3, 1.9), (-1.5, .62, 2.2), (-.6, .28, 2.3), (-.9, .84, 1.6), (.2, .6, 1.7), (-3.2, .7, 1.8), (-1.6, .12, 1.4))]
    for z in range(13):
        for i in range(-6, 7):
            for j in range(-6, 7):
                h = (z + .5) / 13; r = 4.9 * math.sqrt(max(0, 1 - ((h - .42) / (.58 if h > .42 else .5)) ** 2)) + .25
                if math.hypot(i, j) <= r: b.set(i, j, z, spot if any(math.dist((i, j, z), (4.6 * math.sin(math.pi * d) * math.cos(a), 4.6 * math.sin(math.pi * d) * math.sin(a), d * 13)) < q for a, d, q in dots) else shell_)
    prop('egg', b, (x, -8, 9), 2.7, 24, -7)

def loose(x):
    """A few more bones."""
    old = ('#fff2d4', '#ecd6aa')
    def one(long): b = Blocks().fill((-long, long), (0, 1), (0, 1), old); [b.fill((e, e + 1), (0, 1), (z, z + 1), old) for e in (-long - 1, long) for z in (-1, 1)]; return b
    prop('bone1', one(5), (x - 8, -12, 15), 2.6, 24, 0); prop('bone2', one(4), (x + 10, -16, 22), 2.6, 10, -58); prop('bone3', one(4), (x - 14, -4, 24), 2.6, 40, 50)

PROPS = dict(shovel=shovel, egg=egg, bones=loose)

def isles():
    """Small rocks in the water with crystals on them. They pass between the shiba and the gate."""
    rng = np.random.default_rng(8); cold, v = [], 4.4; q = v / math.sqrt(2); i0, j0, X, Y = lattice(0, LONG, -50, 50, v); occ = np.zeros(X.shape + (14,), bool); shade = np.zeros(occ.shape)
    for x, r, what, *more in GROUPS:
        for m in range(round(r / 2.6)):                # a heap of cubes, the biggest in the middle
            t = 0 if m == 0 else rng.uniform(-1, 1); cx, cy, side = x + t * r, rng.uniform(-9, 12), int(rng.integers(2, 5)); high = max(1, round((1 - abs(t)) * r / 7 + rng.uniform(0, 1.6))); i, j = round((cx + cy) / q / 2) - i0, round((cy - cx) / q / 2) - j0
            occ[i - side // 2:i - side // 2 + side, j - side // 2:j - side // 2 + side, :high] = True; shade[i - side // 2:i - side // 2 + side, j - side // 2:j - side // 2 + side, :high] = rng.random()
        if more: cold.extend(bunch(rng, x, -2, 6, *more, what)); cold.extend(bunch(rng, x - r * .85, -8, 0, more[0] * .3, 4, 'ice'))
        else: PROPS[what](x)
        cold.extend(bunch(rng, x + r * .8, -10, 0, 20, 4, 'teal'))
    a, b, light = (lin(h) for h in (('#4a80b4', '#38699c', '#7fc0e0') if NIGHT else ('#5cc0d2', '#3fa3bd', '#c2f6f0')))
    def paint(i, j, k, top): f = shade[i, j, k][:, None]; col = a * f + b * (1 - f); return col * .5 + light * .5 if top else col
    shell('isle', occ, paint, i0, j0, hazy('isle', '#174a78' if NIGHT else DAY['haze'], 60, 420, .5, .25, 16), v); rods('cold', cold, crystal_paint('cold', .6 if NIGHT else .25))

if __name__ == '__main__':
    t0 = time.time(); path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'wide'; reset()
    if NIGHT: world([(0, '#4a86cc'), (.5, '#2f62aa'), (1, '#24508f')], 1.0)
    else: world([(0, '#d6fbf8'), (.4, '#9fe2ee'), (1, '#62b6da')], DAY['sky']); sun((-.5, -.7, .75), '#f4fdff', DAY['sun'] if what != 'isles' else 1.5, 14)
    if what == 'isles':
        isles(); window = ISLES
        if NIGHT: sun((.7, -.5, .5), '#ffdcae', 1.5, 10)
    else:
        view = VIEWS[what]; build(view); window = (0, 0, *view['size']); c, s_ = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
        open(path.replace('.png', '.json'), 'w').write(json.dumps([[x, round((big * .93 - 4) * c + (y - 20) * s_, 1), big] for x, big, _, _, y in view['bunches'] if big > 60]))
    print('built', round(time.time() - t0, 1)); camera(*window, q); shoot(path, spp); print('took', round(time.time() - t0, 1))
