"""The mountain lake: one strip that repeats every LONG units, so it can scroll forever. 1 unit = 1 pixel."""
import sys, math, time
from vox import *
LONG = 1200
V = 2.5 * math.sqrt(2)          # size of a block. The blocks stand at 45 degrees, so we see two sides of each
A = LONG / 2.5                  # one period, counted in half blocks

def noise(x, y, cell, seed, cy=None):
    """Smooth random hills between 0 and 1 that repeat every LONG in x."""
    cy = cy or cell
    nx = max(1, round(LONG / cell)); rng = np.random.default_rng(seed); table = rng.random((nx, 512))
    u, v = np.asarray(x) / LONG * nx, np.asarray(y) / cy
    i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    f = lambda p, q: table[p % nx, q % 512]
    return (f(i, j) * (1 - a) + f(i + 1, j) * a) * (1 - b) + (f(i, j + 1) * (1 - a) + f(i + 1, j + 1) * a) * b

def terrain(name, occ, top, side, i0, j0, material):
    """occ[i, j, k] says where the blocks are. top and side give a color for every block."""
    verts, cols = [], []
    q = V / math.sqrt(2)
    for n, corners in SIDES:
        if n == (0, 0, -1): continue
        nb = np.zeros_like(occ)
        src = tuple(slice(max(0, d), None if d >= 0 else d) for d in n); dst = tuple(slice(max(0, -d), None if d <= 0 else -d) for d in n)
        nb[dst] = occ[src]
        idx = np.argwhere(occ & ~nb)
        if n[2] == 0: idx = idx[(idx[:, 0] > 0) & (idx[:, 1] > 0) & (idx[:, 0] < occ.shape[0] - 1) & (idx[:, 1] < occ.shape[1] - 1)]
        c = (idx[:, None, :] + np.array(corners)[None]).astype(np.float32)
        gi, gj = c[..., 0] + i0, c[..., 1] + j0
        verts.append(np.stack([(gi - gj) * q, (gi + gj) * q, c[..., 2] * V], -1))
        cols.append((top if n[2] else side)[idx[:, 0], idx[:, 1], idx[:, 2]])
    return mesh(name, np.concatenate(verts), np.concatenate(cols), material)

def hazy(name, haze, start, end, most, low=0.0, low_height=30.0):
    """A matte paint that fades into the haze with distance, and close to the water."""
    m = paint_material(name, 0.9, 0)
    t = m.node_tree; p = t.nodes['Principled BSDF']; out = t.nodes['Material Output']
    geo = t.nodes.new('ShaderNodeNewGeometry'); xyz = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Position'], xyz.inputs[0])
    far = t.nodes.new('ShaderNodeMapRange'); t.links.new(xyz.outputs['Y'], far.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (start, end, 0, most)): far.inputs[k].default_value = v
    mist = t.nodes.new('ShaderNodeMapRange'); t.links.new(xyz.outputs['Z'], mist.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (0, low_height, low, 0)): mist.inputs[k].default_value = v
    add = t.nodes.new('ShaderNodeMath'); add.use_clamp = True; t.links.new(far.outputs[0], add.inputs[0]); t.links.new(mist.outputs[0], add.inputs[1])
    e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(haze), 1)
    mix = t.nodes.new('ShaderNodeMixShader'); t.links.new(add.outputs[0], mix.inputs[0]); t.links.new(p.outputs[0], mix.inputs[1]); t.links.new(e.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

def water(near, deep, wave=0.35, ends=780, rough=0.05):
    m = bpy.data.materials.new('water'); m.use_nodes = True
    t = m.node_tree; p = t.nodes['Principled BSDF']; L = t.links.new
    new = lambda kind, **kw: (lambda n: ([setattr(n, k, v) for k, v in kw.items()], n)[1])(t.nodes.new(kind))
    geo = new('ShaderNodeNewGeometry'); xyz = new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], xyz.inputs[0])
    def math_(op, a, b=None):
        n = new('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    angle = math_('MULTIPLY', xyz.outputs['X'], 2 * math.pi / LONG)
    def ripples(sx, sy, seed):
        R = LONG / (2 * math.pi) / sx
        c = new('ShaderNodeCombineXYZ'); L(math_('MULTIPLY', math_('COSINE', angle), R), c.inputs[0]); L(math_('MULTIPLY', math_('SINE', angle), R), c.inputs[1]); L(math_('DIVIDE', xyz.outputs['Y'], sy), c.inputs[2])
        n = new('ShaderNodeTexNoise', noise_dimensions='4D'); n.inputs['W'].default_value = seed; n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 2; L(c.outputs[0], n.inputs['Vector'])
        return n.outputs[0]
    h = math_('ADD', math_('MULTIPLY', ripples(38, 34, 1), 1.0), math_('MULTIPLY', ripples(13, 15, 5), 0.35))
    b = new('ShaderNodeBump'); b.inputs['Strength'].default_value = wave; b.inputs['Distance'].default_value = 1.0; L(h, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    ramp = new('ShaderNodeValToRGB'); L(math_('DIVIDE', xyz.outputs['Y'], 700), ramp.inputs[0])
    e = ramp.color_ramp.elements; e[0].color = (*lin(near), 1); e[1].color = (*lin(deep), 1); e[1].position = 0.7
    L(ramp.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['IOR'].default_value = 1.33; p.inputs['Specular IOR Level'].default_value = 0.6
    me = bpy.data.meshes.new('water'); me.from_pydata([(-900, 0, 0), (LONG + 900, 0, 0), (LONG + 900, ends, 0), (-900, ends, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('water', me); bpy.context.scene.collection.objects.link(o)
    return o

# x, height, half width, how far back, turn. Tall ones stand behind, so the range overlaps.
PEAKS = [(40, 96, 120, 190, 0.3), (165, 130, 150, 210, 1.1), (255, 88, 90, 130, 2.0), (345, 108, 120, 200, 0.7), (455, 142, 165, 215, 1.9), (560, 96, 100, 135, 0.2),
         (640, 120, 125, 205, 2.6), (745, 84, 95, 130, 1.4), (835, 136, 160, 215, 0.9), (950, 104, 105, 150, 2.3), (1030, 140, 165, 220, 1.25), (1140, 86, 95, 130, 1.7),
         (100, 82, 170, 440, 0.5), (300, 90, 160, 460, 1.3), (530, 78, 170, 430, 2.2), (725, 92, 175, 455, 1.9), (925, 84, 160, 440, 1.6), (1115, 88, 170, 460, 2.8)]  # the last six are the pale ones far away

def mountains(SHORE=690, DEEP=520):
    a = np.arange(-70, int(A) + 70); b0, b1 = int((SHORE - 30) / 2.5), int((SHORE + DEEP) / 2.5)
    i0, i1 = (a[0] + b0) // 2 - 1, (a[-1] + b1) // 2 + 2
    j0, j1 = (b0 - a[-1]) // 2 - 1, (b1 - a[0]) // 2 + 2
    gi, gj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing='ij')
    X, Y = (gi - gj) * 2.5, (gi + gj + 1) * 2.5
    inside = (X >= -170) & (X <= LONG + 170) & (Y >= SHORE - 30) & (Y <= SHORE + DEEP)
    wob = (noise(X, Y, 100, 3) - 0.5) * 46 + (noise(X, Y, 40, 4) - 0.5) * 18
    H = np.zeros_like(X, float)
    for px, h, w, back, turn_ in PEAKS:
        dx = (X + wob * 0.8 - px + LONG / 2) % LONG - LONG / 2
        dy = (Y + (noise(X, Y, 60, 9) - 0.5) * 40 - SHORE - back) / 1.1
        ang = np.arctan2(dy, dx)
        ridge = 1 + 0.2 * np.cos(3 * ang + turn_ * 3) + 0.13 * np.cos(5 * ang + turn_ * 7) + 0.07 * np.cos(9 * ang + turn_)  # arms that run down from the top
        d = np.hypot(dx, dy) / w * ridge
        H = np.maximum(H, h * (np.clip(1 - d, 0, 1) * 0.72 + 0.28 * np.exp(-(d / 0.2) ** 2)))
    crag = 1 - np.abs(2 * noise(X, Y, 44, 5) - 1); fine = 1 - np.abs(2 * noise(X, Y, 19, 15) - 1)
    H = H * (0.78 + 0.26 * crag + 0.12 * fine)
    shore = SHORE + (noise(X, Y * 0, 120, 12) - 0.5) * 50 + (noise(X, Y * 0, 34, 13) - 0.5) * 16
    ground = np.clip((Y - shore) / 12, 0, 1) * (4 + 9 * noise(X, Y, 80, 14)) + np.clip((Y - shore) / 150, 0, 1) * 16
    H = np.where(Y > shore, np.maximum(H * np.clip((Y - shore) / 45, 0, 1), ground), 0)
    K = np.where(inside & (Y > shore), np.maximum(1, np.round(H / V)), 0).astype(int)
    tall = K.max() + 12
    k = np.arange(tall)[None, None, :]
    occ = k < K[..., None]
    z = k * V
    n1 = noise(X, Y, 26, 21)[..., None]; n2 = noise(X, Y, 9, 22)[..., None]
    shape = occ.shape + (3,)
    pick = lambda *c: np.array([lin(h) for h in c])
    rock, rock2, snow, blue, grass, grass2 = pick('#7389ae', '#506791', '#ffffff', '#d6e8fc', '#5fae7a', '#3f9270')
    gx, gy = np.gradient(H); steep = np.hypot(gx, gy) / V
    line = (40 + 24 * (n1 - 0.5) + 12 * (n2 - 0.5)) + np.clip(steep - 0.95, 0, 1.2)[..., None] * 34
    t = np.clip((z - line) / 6, 0, 1)[..., None]
    veg = np.clip((26 + 20 * (n1 - 0.5) - z) / 8, 0, 1)[..., None]
    stone = rock * n2[..., None] + rock2 * (1 - n2[..., None])
    green = grass * n1[..., None] + grass2 * (1 - n1[..., None])
    base = stone * (1 - veg) + green * veg
    top = np.broadcast_to(base * (1 - t) + snow * t, shape).copy()
    t2 = np.clip((z - line - 9) / 10, 0, 1)[..., None]
    side = np.broadcast_to(base * (1 - t2) + blue * t2, shape).copy()
    # pines along the shore and up the lower slopes
    rng = np.random.default_rng(8); leaf = [pick('#2f8065', '#256f5c'), pick('#3b9170', '#2c7d63'), pick('#57a679', '#3e8f69')]
    spots = np.argwhere(inside & (Y > shore + 8) & (Y < shore + 150) & (H < 30) & (X >= 0) & (X < LONG)); rng.shuffle(spots)
    taken = {}
    per = int(A) // 2
    for (i, j) in spots:
        x, y = X[i, j], Y[i, j]
        if rng.random() > 0.1 + 0.9 * noise(np.array(x), np.array(y), 90, 31) ** 1.5: continue
        key = (int(x // 13), int(y // 17))
        if key in taken or len(taken) > 230: continue
        taken[key] = 1
        big = rng.integers(0, 3); lt, ls = leaf[rng.integers(0, 3)]
        for shift in (-per, 0, per):
            ii, jj = i + shift, j - shift
            if not (4 < ii < occ.shape[0] - 5 and 4 < jj < occ.shape[1] - 5): continue
            g = K[i, j]
            for lvl, r in enumerate([[2, 2, 1, 1, 0], [2, 2, 1, 2, 1, 1, 0], [3, 2, 2, 1, 2, 1, 1, 0, 0]][big]):
                kk = g + 1 + lvl
                if kk >= tall: break
                for di in range(-r, r + 1):
                    for dj in range(-r, r + 1):
                        if abs(di) + abs(dj) > r + (r > 1): continue
                        occ[ii + di, jj + dj, kk] = True; top[ii + di, jj + dj, kk] = lt; side[ii + di, jj + dj, kk] = ls
            occ[ii, jj, g] = True; side[ii, jj, g] = lin('#7a5a44'); top[ii, jj, g] = lin('#7a5a44')
    return occ, top, side, i0, j0

if __name__ == '__main__':
    t0 = time.time()
    s = reset()
    world(SKY, 0.95); sun(SUN, *(('#cfe0ff', 1.35, 3) if NIGHT else ('#ffeecb', 3.1, 5)))
    occ, top, side, i0, j0 = mountains()
    terrain('land', occ, top, side, i0, j0, hazy('land', '#2c5a8e' if NIGHT else '#cfe8fb', 700, 1200, 0.8, 0.2, 26))
    water(*(('#146b8c', '#123f74') if NIGHT else ('#2fb4cf', '#2a86c4')))
    print('built', round(time.time() - t0, 1), occ.shape)
    q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
    left, wide = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, LONG)
    camera(left, 0, wide, 320, q)
    shoot(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 32)
    print('took', round(time.time() - t0, 1))
