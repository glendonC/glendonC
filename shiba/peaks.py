"""Seorak: the granite peaks of the real mountain, above a sea of clouds, seen from near the top. 1 unit = 1 pixel on the card.
Usage: peaks.py out.png scale samples [wide|tall|bank] [goat]
The goat moves, so it is not in the picture: every pose gets a small one of its own, out-goat-<pose>.png, and out-goat.json says where it
belongs. With "goat" at the end only those are rendered."""
import json
from ground import *
S = 2.9                                  # size of a block, the same as the shiba's

# rocks: middle, how far back, height, half width, shape (small = flat top with steep sides, 1 = pointed)
VIEWS = {
  'wide': dict(size=(846, 330), pavilion=(176, 70), summit=(742, 170), goat=(648, 215), rocks=[
     (742, 170, 246, 62, .74), (648, 215, 208, 50, .85), (806, 130, 176, 40, .75), (700, 110, 142, 30, .7), (598, 160, 118, 27, .75), (842, 190, 216, 42, .8), (772, 84, 104, 26, .65), (670, 70, 72, 20, .6),
     (468, 330, 96, 38, .9), (418, 300, 66, 24, .8), (520, 340, 120, 40, .9), (560, 260, 88, 24, .75),
     (36, 330, 112, 52, .9), (110, 360, 82, 44, .95), (240, 350, 74, 40, .9), (310, 370, 70, 46, .9), (366, 330, 58, 26, .8),
     (176, 70, 112, 34, .28), (134, 96, 74, 22, .5), (222, 110, 58, 18, .6), (24, 120, 60, 26, .6)]),
  'tall': dict(size=(470, 400), pavilion=(96, 80), summit=(404, 190), goat=(318, 236), rocks=[
     (404, 190, 334, 72, .74), (318, 236, 294, 52, .85), (462, 150, 236, 44, .75), (360, 124, 162, 32, .7), (284, 200, 128, 28, .75), (436, 100, 128, 28, .65), (336, 84, 82, 20, .6), (248, 262, 84, 24, .8),
     (204, 340, 118, 42, .9), (156, 362, 84, 38, .9), (56, 344, 148, 50, .9), (6, 350, 104, 40, .9), (112, 372, 66, 34, .9),
     (96, 80, 146, 36, .28), (54, 106, 96, 24, .5), (142, 120, 74, 20, .6), (8, 124, 80, 26, .6)]) }

def spires(X, Y, rocks):
    """How high the rock is at every spot. Each rock is a bundle of columns, split by cracks."""
    H, own = np.zeros(X.shape), np.zeros(X.shape)
    wx = (noise(X, Y, 60, 3) - .5) * 16 + (noise(X, Y, 20, 4) - .5) * 9; wy = (noise(X, Y, 60, 5) - .5) * 16 + (noise(X, Y, 20, 6) - .5) * 9
    lift, crack = cells(X + wx * .5, Y + wy * .5, 15, 7)
    for cx, back, h, w, q in rocks:
        dx, dy = X + wx - cx, (Y + wy - back) * 1.1; ang = np.arctan2(dy, dx)
        r = np.hypot(dx, dy) / w * (1 + .11 * np.cos(3 * ang + cx) + .08 * np.cos(5 * ang + 2 * cx) + .05 * np.cos(9 * ang + 3 * cx))
        body = h * np.clip(1 - r ** 2.3, 0, 1) ** q; rough = np.clip(r * 1.5, .25, 1) if q > .4 else np.clip(r - .75, 0, 1)
        body = body * (1 - rough * (.2 * (1 - lift) + .13 * crack)); own = np.where(body > H, h, own); H = np.maximum(H, body)
    return H, own, crack

def blocks(X, Y, H, v):
    K = np.maximum(0, np.round(H / v)).astype(int); return K, np.arange(K.max() + 14)[None, None, :]

def build(view):
    wide, high = view['size']; i0, j0, X, Y = lattice(-50, wide + 50, -20, 460, S); H, own, crack = spires(X, Y, view['rocks']); H[(X < -48) | (X > wide + 48) | (Y > 455)] = 0
    ledge = np.zeros(X.shape, bool)
    if 'goat' in view:                                # a flat place for four hooves, and rough steps around it
        x, y = view['goat']; top_ = np.quantile(H[np.hypot(X - x, Y - y) < 9], .75); d = np.hypot((X - x + 4) / 19, (Y - y + 4) / 9.5); ledge = d < 1; step = np.floor(cells(X, Y, 8, 77)[0] * 5) * S * 1.2
        H = np.where(ledge, top_, np.where(d < 2.6, np.minimum(np.maximum(H, top_ - 6 - 34 * (d - 1) - 55 * (d - 1) ** 2 - step), top_ - S * 1.2 - step * .8), H))
    K, k = blocks(X, Y, H, S); occ = k < K[..., None]; z = k * S; shape = occ.shape + (3,); pick = lambda *c: np.array([lin(h) for h in c], np.float32)
    n1, n2 = noise(X, Y, 34, 21)[..., None], noise(X, Y, 8, 22)[..., None]; tone, _ = cells(X, Y, 11, 9)
    pale, warm, gray, seam, moss, moss2 = pick('#f3ebdb', '#e0cfb2', '#aeb5c4', '#7f8aa4', '#7fb56c', '#4f9660')
    face = (pale * (1 - n2) + gray * n2)[:, :, None, :]; face = face * (1 - .45 * crack[..., None, None]) + seam * .45 * crack[..., None, None]; face = face * (.9 + .16 * tone[..., None, None])
    band = np.clip(np.sin(z / 9.5 + 5 * n1[..., 0][..., None]) - .55, 0, 1)[..., None]; side = np.broadcast_to(face, shape).astype(np.float32) * (1 - .22 * band)
    gx, gy = np.gradient(H); flat = np.clip(1.5 - np.hypot(gx, gy) / S, 0, 1)[..., None]; low = np.clip(1.15 - z / np.maximum(own, 1)[..., None], 0, 1)
    green = (flat * np.clip(low * 1.7, 0, 1) * (n1[..., 0][..., None] > .3))[..., None]; green[ledge] = np.maximum(green[ledge], .85 * (n2[ledge][:, None] > .38)); top = np.broadcast_to((pale * .6 + warm * .4)[None, None, None, :], shape).astype(np.float32); top = top * (1 - green) + (moss * n2[:, :, None] + moss2 * (1 - n2[:, :, None])) * green
    # pines on the ledges
    rng = np.random.default_rng(5); leaf = [pick('#2f8062', '#23664f'), pick('#3f9468', '#2f7a58')]
    good = (H > 14) & (np.hypot(gx, gy) < 1.7 * S) & (X > 0) & (X < wide); spots = np.argwhere(good); rng.shuffle(spots); taken = set(); n = 0
    for i, j in spots:
        key = (int(X[i, j] // 9), int(Y[i, j] // 9)); share = H[i, j] / max(own[i, j], 1)
        if key in taken or n > 240 or rng.random() > (.75 if share < .55 else .4 if share < .85 else .22): continue
        if any(abs(X[i, j] - x) < 36 and abs(Y[i, j] - y) < 40 for x, y in (view['pavilion'], view['summit'], view.get('goat', (-999, 0)))): continue
        taken.add(key); n += 1; lt, ls = leaf[rng.integers(0, 2)]; layers = [2, 1, 2, 1, 1, 0] if rng.random() < .5 else [1, 1, 1, 0]
        if H[max(0, i - 2):i + 3, max(0, j - 2):j + 3].max() > H[i, j] + 2.5 * S: continue          # it would be half inside the rock
        for lvl, r in enumerate(layers):
            kk = K[i, j] + 1 + lvl
            if kk >= occ.shape[2]: break
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    if abs(a) + abs(b) <= r + (r > 1) and 0 < i + a < occ.shape[0] and 0 < j + b < occ.shape[1]: occ[i + a, j + b, kk] = True; top[i + a, j + b, kk] = lt; side[i + a, j + b, kk] = ls
        if K[i, j] < occ.shape[2]: occ[i, j, K[i, j]] = True; side[i, j, K[i, j]] = lin('#7a5a44')
    terrain('rocks', occ, top, side, i0, j0, hazy('rocks', '#2f5f96' if NIGHT else '#d5ebfb', 120, 460, .8, .75, 46), S)
    put_pavilion(view['pavilion'], X, Y, H); put_flag(view['summit'], X, Y, H); return X, Y, H

def heap(rng, x, y, r, side=(1, -1)):
    """One cloud: a few big round lumps next to each other, smaller ones all over their upper half, and even smaller ones on those."""
    out = []
    for m in range(int(rng.integers(3, 6))):
        b = r * rng.uniform(.62, 1) * (1 if m == 0 else .8); c = np.array([x + rng.uniform(-1.5, 1.5) * r * (m > 0), y + rng.uniform(-.35, .35) * r, b * rng.uniform(.05, .3)]); out.append((*c, b))
        for _ in range(9):
            a, up = rng.uniform(-math.pi, math.pi), rng.uniform(.1, .98); flat = math.sqrt(1 - up * up); d = np.array([math.cos(a) * flat, -abs(math.sin(a)) * flat * rng.uniform(.3, 1), up]); p = b * rng.uniform(.3, .5); q = c + d * b * .78; out.append((*q, p))
            for _ in range(3): a, up = rng.uniform(-math.pi, math.pi), rng.uniform(.2, .98); flat = math.sqrt(1 - up * up); out.append((*(q + np.array([math.cos(a) * flat, -abs(math.sin(a)) * flat, up]) * p * .8), p * rng.uniform(.34, .52)))
    return out

def clouds(name, lumps, box, floor, v=2.7, soft=3.2):
    """Turns the lumps into blocks and paints them: white where they face the light, a little of the sky's blue where they turn away and where two of them meet."""
    lumps = [l for l in lumps if l[3] > 1.7 * v]; x0, x1, y0, y1 = box; i0, j0, X, Y = lattice(x0 - 8, x1 + 8, y0 - 8, y1 + 8, v);          # anything smaller is a spike, not a lump
    tall = int(max(z + r for _, _, z, r in lumps) / v) + 3; Z = (np.arange(tall) + .5) * v; keep = (X > x0) & (X < x1) & (Y > y0) & (Y < y1); q = v / math.sqrt(2)
    occ = np.zeros((*X.shape, tall), bool); N = np.zeros((*occ.shape, 3), np.float32); W = np.zeros(occ.shape, np.float32)
    for x, y, z, r in lumps:
        far = r + soft * 1.6; ci, cj = (x + y) / q / 2 - i0, (y - x) / q / 2 - j0; w = int(far / q / math.sqrt(2)) + 2; a, b, c, d = max(0, int(ci) - w), int(ci) + w + 1, max(0, int(cj) - w), int(cj) + w + 1; e, f = max(0, int((z - far) / v)), max(0, int((z + far) / v) + 2)
        if a >= X.shape[0] or c >= X.shape[1] or b <= 0 or d <= 0 or f <= 0: continue
        dx, dy, dz = (X[a:b, c:d] - x)[..., None], (Y[a:b, c:d] - y)[..., None], (Z[e:f] - z)[None, None, :]; dist = np.sqrt(dx ** 2 + dy ** 2 + dz ** 2); occ[a:b, c:d, e:f] |= dist < r
        g = np.exp(-((dist - r) / soft) ** 2); W[a:b, c:d, e:f] += g; N[a:b, c:d, e:f] += g[..., None] * np.stack(np.broadcast_arrays(dx, dy, dz), -1) / np.maximum(dist, 1)[..., None]
    occ[..., :max(1, round(floor / v))] = True; occ &= keep[..., None]; light = np.array((-.55, -.25, .8) if NIGHT else (.6, -.3, .74)); light = light / np.linalg.norm(light); white, blue, haze = (lin(h) for h in (('#dbe7ff', '#5f8bd0', '#6f9ad4') if NIGHT else ('#ffffff', '#a6cdf4', '#eef6ff')))
    def paint(i, j, k, up):
        w = W[i, j, k]; nrm = N[i, j, k] / np.maximum(np.linalg.norm(N[i, j, k], axis=1), 1e-3)[:, None]; meet = np.clip(w - 1.05, 0, 1.2); z = Z[k]; t = np.clip(.52 + .62 * (nrm @ light) - .3 * meet, 0, 1); t = np.where(w < .05, .45, t); t = t + (.62 - t) * np.clip(1 - z / 16, 0, 1) * .8; t = (t * t * (3 - 2 * t))[:, None]; far = (.92 * np.clip((Y[i, j] - 120) / 380, 0, 1) ** .8)[:, None]
        col = blue * (1 - t) + white * t; return (col * (1 - far) + haze * far) * (1.02 if up else .98)
    m = paint_material(name, 1, 0, emit=.9); t = m.node_tree; p = t.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = 0; dim = t.nodes.new('ShaderNodeMixRGB'); dim.blend_type = 'MULTIPLY'; dim.inputs[0].default_value = 1; dim.inputs[2].default_value = (.07, .07, .07, 1)      # they glow by themselves, so no hard shadows fall on them
    t.links.new(next(a for a in t.nodes if a.type == 'ATTRIBUTE').outputs['Color'], dim.inputs[1]); t.links.new(dim.outputs[0], p.inputs['Base Color']); shell(name, occ, paint, i0, j0, m, v)

def sea(wide, seed=2):
    """A sea of clouds. Everything below the peaks is under it."""
    rng = np.random.default_rng(seed); lumps = []
    for y, r in ((-44, 25), (-8, 30), (36, 27), (84, 26), (132, 23), (186, 21), (240, 19), (300, 17), (360, 15), (420, 13), (480, 11), (540, 10)):
        x = -70 + rng.uniform(0, r)
        while x < wide + 70: lumps += heap(rng, x, y + rng.uniform(-10, 10), r * rng.uniform(.7, 1.2)); x += r * rng.uniform(1.5, 2.6)
    clouds('sea', lumps, (-60, wide + 60, -70, 560), 6)

BANK = (0, -14, LONG, 74)
def bank(seed=9):
    """One long cloud that repeats, to drift past in front of the mountain."""
    rng = np.random.default_rng(seed); lumps = []
    for y, r in ((-14, 22), (16, 29)):
        x = rng.uniform(0, r); 
        while x < LONG - r: lumps += heap(rng, x, y + rng.uniform(-6, 6), r * rng.uniform(.6, 1.2)); x += r * rng.uniform(1.5, 2.8)
    clouds('bank', [(x + s, y, z, r) for x, y, z, r in lumps for s in (-LONG, 0, LONG) if -170 < x + s < LONG + 170], (-100, LONG + 100, -48, 52), 4)

def put_pavilion(at, X, Y, H, size=2.3):
    """A small Korean pavilion with a curved roof."""
    b = Blocks().fill((-6, 6), (-6, 6), (0, 1), '#d8d2c6'); red, teal, tile, ridge = '#c9452c', '#2b9180', ('#4a5b70', '#33415a'), '#7e90a8'
    for x in (-5, 0, 5):
        for y in (-5, 0, 5):
            if x or y: b.fill((x, x), (y, y), (2, 8), red)
    b.fill((-6, 6), (-6, 6), (9, 9), teal)
    for x in range(-6, 7, 2): b.set(x, -6, 9, '#f2b23c'); b.set(-6, x, 9, '#f2b23c')
    for z, r in enumerate((10, 9, 7, 5, 4, 3, 2, 1)):
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                corner = min(abs(x), abs(y)); up = (2 if corner >= 9 else 1 if corner >= 7 else 0) if z < 2 else 0
                b.set(x, y, 10 + z + up, ridge if abs(abs(x) - abs(y)) == 0 and z > 0 else tile)
    b.fill((0, 0), (0, 0), (18, 20), '#f2b23c'); near = np.hypot(X - at[0], Y - at[1]) < 14
    o = solid('pavilion', b, hazy('pavilion', '#2f5f96' if NIGHT else '#d5ebfb', 120, 460, .8), (.5, .5, 0), size, grain=.03); o.location = (at[0], at[1], float(np.median(H[near])) - 2); o.rotation_euler[2] = math.radians(28)
    if NIGHT:                                         # somebody left the light on
        w = solid('window', Blocks().fill((-3, 3), (-3, 3), (3, 8), '#ffc65c'), paint_material('window', .9, 0, emit=2.2), (.5, .5, 0), size); w.location, w.rotation_euler = o.location, o.rotation_euler
        for a, b_ in ((0, -1), (-1, 0), (1, 0)): d = bpy.data.lights.new('lamp', 'POINT'); d.energy = 5e4; d.color = lin('#ffb24a'); d.shadow_soft_size = 3; p = bpy.data.objects.new('lamp', d); p.location = o.location + Vector((a * 13, b_ * 13, 11)); bpy.context.scene.collection.objects.link(p)

def put_flag(at, X, Y, H, size=2.6):
    """Somebody made it to the top."""
    b = Blocks().fill((0, 0), (0, 0), (0, 13), '#fff6e4'); b.set(0, 0, 14, '#ffc83a')
    for x in range(1, 9):
        for z in range(13 - round((9 - x) * .62), 14): b.set(x, 0, z - (1 if 3 <= x <= 5 else 0), ('#ff9a2e', '#e9791a') if x % 9 != 8 else '#ffb95c')
    near = np.hypot(X - at[0], Y - at[1]) < 12; o = solid('flag', b, paint_material('flag', .8, 0, emit=.35 if NIGHT else .15), (.5, .5, 0), size, grain=.02); o.location = (at[0], at[1] - 6, float(H[near].max()) - 3); o.rotation_euler[2] = math.radians(24)

POSES = ('graze', 'nibble', 'look', 'chew', 'stare', 'blink')
def goat(pose):
    """The wild goats of Seoraksan stand in places like this. Most of the time it eats. Sometimes it looks at you."""
    b = Blocks(); coat, shade, dark, horn, pink = ('#fbf6ec', '#d5cbbd'), ('#e4dacb', '#c2b7a7'), ('#6b5f5a', '#544a46'), ('#8d6a4a', '#6f5138'), ('#f0b9a8', '#d99d8c'); eye = ('#2b2523', '#2b2523')
    b.fill((0, 9), (-2, 2), (6, 10), coat).fill((1, 8), (-2, 2), (5, 5), shade); b.fill((10, 10), (0, 0), (10, 11), coat)
    for x in (1, 2, 7, 8):
        for y in (-2, 2): b.fill((x, x), (y, y), (1, 5), coat if x in (1, 7) else shade); b.fill((x, x), (y, y), (0, 0), dark)
    if pose in ('graze', 'nibble'):                   # nose in the grass
        up = pose == 'nibble'; b.fill((-2, 0), (-1, 1), (6, 9), coat).fill((-4, -2), (-1, 1), (4 + up, 7 + up), coat).fill((-7, -4), (-2, 2), (3 + up, 6 + up), coat).fill((-7, -5), (-1, 1), (0 + up, 2 + up), shade); b.fill((-7, -7), (-1, 1), (0 + up, 0 + up), dark)
        for y in (-2, 2): b.set(-6, y, 5 + up, eye); b.fill((-4, -3), (y + (y > 0) - (y < 0), y + (y > 0) - (y < 0)), (5 + up, 5 + up), shade)
        for y in (-1, 1):
            for x, z in ((-6, 7), (-5, 7), (-5, 8), (-4, 8), (-4, 9), (-3, 9), (-2, 10), (-1, 10)): b.set(x, y, z + up, horn)
    elif pose in ('look', 'chew'):                    # it watches the shiba
        b.fill((-2, 1), (-1, 1), (9, 12), coat).fill((-4, 0), (-2, 2), (11, 14), coat).fill((-7, -5), (-1, 1), (12, 13), coat).fill((-7, -5), (-1 - (pose == 'chew'), 1 - (pose == 'chew')), (11, 11), shade); b.fill((-7, -7), (-1, 1), (13, 13), dark); b.fill((-5, -4), (0, 0), (8, 10), shade); b.set(-4, 0, 7, shade)
        for y in (-2, 2): b.fill((-3, -3), (y, y), (13, 13), eye); b.fill((0, 1), (y + (1 if y > 0 else -1), y + (1 if y > 0 else -1)), (12, 12), shade)
        for y in (-1, 1):
            for x, z in ((-1, 15), (-1, 16), (0, 16), (0, 17), (1, 17), (1, 18), (2, 18), (3, 18), (3, 17)): b.set(x, y, z, horn)
    else: b.fill((-2, 1), (-1, 1), (9, 12), coat)
    return b

def stare(shut):
    """Its head, straight into the camera. x = 0 is the middle of its face."""
    b = Blocks(); coat, shade, dark, horn = ('#fbf6ec', '#d5cbbd'), ('#e4dacb', '#c2b7a7'), ('#6b5f5a', '#544a46'), ('#8d6a4a', '#6f5138')
    b.fill((-2, 2), (-2, 2), (10, 14), coat).fill((-1, 1), (-4, -3), (9, 11), coat); b.set(0, -4, 11, dark); b.fill((0, 0), (-4, -4), (6, 8), shade)
    for side in (-1, 1):
        b.set(2 * side, -2, 13, shade if shut else ('#2b2523', '#2b2523')); b.fill(tuple(sorted((3 * side, 5 * side))), (-1, -1), (12, 12), shade)
        for x, y, z in ((1, 0, 15), (1, 0, 16), (1, 1, 17), (2, 1, 16), (2, 1, 17), (2, 1, 18), (3, 2, 18), (3, 2, 19)): b.set(x * side, y, z, horn)
    return b

def put_goat(at, X, Y, H, pose='look', size=2.3):
    near = np.hypot(X - at[0], Y - at[1]) < 9; turn = math.radians(20); coat = lambda: paint_material('goat', .85, 0, emit=.2 if NIGHT else .1); place = Vector((at[0], at[1] - 4, float(H[near].max()) - 1))
    body = solid('goat', goat(pose), coat(), (3, .5, 0), size, grain=.03); body.location = place; body.rotation_euler[2] = turn; out = [body]
    if pose in ('stare', 'blink'):
        neck = place + Vector((-4.6 * size * math.cos(turn), -4.6 * size * math.sin(turn) - 1, 0)); head = solid('head', stare(pose == 'blink'), coat(), (.5, .5, 0), size, grain=.03); head.location = neck; out.append(head)
        if NIGHT and pose == 'stare': shine = solid('eyes', Blocks().fill((-2, -2), (-3, -3), (13, 13), '#ffe9a0').fill((2, 2), (-3, -3), (13, 13), '#ffe9a0'), paint_material('eyes', .9, 0, emit=1.2), (.5, .5, 0), size); shine.location = neck; out.append(shine)      # goats' eyes shine in the dark
    return out

if __name__ == '__main__':
    t0 = time.time(); path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'wide'; reset()
    if NIGHT: world(SKY, .75); sun((-.35, .55, .75), '#cfe0ff', 2.2, 4); sun((.6, -.7, .5), '#8fb4ff', .6, 20)
    else: world([(0, '#fff0d6'), (.2, '#d9ecff'), (.55, '#8cc6f6'), (1, '#4c9bea')], .78); sun((.62, -.52, .6), '#ffe6ba', 3.5, 4)
    if what == 'bank': bank(); camera(*BANK, q); shoot(path, spp)
    else:
        view = VIEWS[what]; X, Y, H = build(view); sea(view['size'][0]); print('built', round(time.time() - t0, 1))
        if 'goat' not in sys.argv[5:]: camera(0, 0, *view['size'], q); shoot(path, spp)
        x, y = view['goat']; up = H[np.hypot(X - x, Y - y) < 9].max() * math.cos(math.radians(PITCH)) + y * math.sin(math.radians(PITCH)); window = (round(x) - 34, round(up) - 12, 66, 66); open(path.replace('.png', '-goat.json'), 'w').write(json.dumps(window))
        for o in list(bpy.context.scene.objects): o.is_holdout = o.type == 'MESH'                       # what stands in front of the goat still hides it
        for pose in POSES:
            for o in (goats := put_goat(view['goat'], X, Y, H, pose)): o.is_holdout = False
            camera(*window, q); shoot(path.replace('.png', f'-goat-{pose}.png'), spp); [bpy.data.objects.remove(o) for o in goats]
    print('took', round(time.time() - t0, 1))
