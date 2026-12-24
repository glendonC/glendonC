"""Seorak: the granite peaks of the real mountain, above a sea of clouds, seen from near the top. 1 unit = 1 pixel on the card.
Usage: peaks.py out.png scale samples [wide|tall|bank]"""
from ground import *
S = 2.9                                  # size of a block, the same as the shiba's

# rocks: middle, how far back, height, half width, shape (small = flat top with steep sides, 1 = pointed)
VIEWS = {
  'wide': dict(size=(846, 330), pavilion=(176, 70), rocks=[
     (742, 170, 262, 64, .8), (648, 215, 208, 50, .85), (806, 130, 176, 40, .75), (700, 110, 142, 30, .7), (598, 160, 118, 27, .75), (842, 190, 216, 42, .8), (772, 84, 104, 26, .65), (670, 70, 72, 20, .6),
     (468, 330, 96, 38, .9), (418, 300, 66, 24, .8), (520, 340, 120, 40, .9), (560, 260, 88, 24, .75),
     (36, 330, 112, 52, .9), (110, 360, 82, 44, .95), (240, 350, 74, 40, .9), (310, 370, 70, 46, .9), (366, 330, 58, 26, .8),
     (176, 70, 112, 34, .28), (134, 96, 74, 22, .5), (222, 110, 58, 18, .6), (24, 120, 60, 26, .6)]),
  'tall': dict(size=(470, 400), pavilion=(96, 80), rocks=[
     (404, 190, 326, 74, .8), (318, 236, 226, 48, .85), (462, 150, 236, 44, .75), (360, 124, 162, 32, .7), (284, 200, 128, 28, .75), (436, 100, 128, 28, .65), (336, 84, 82, 20, .6), (248, 262, 84, 24, .8),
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
    K, k = blocks(X, Y, H, S); occ = k < K[..., None]; z = k * S; shape = occ.shape + (3,); pick = lambda *c: np.array([lin(h) for h in c], np.float32)
    n1, n2 = noise(X, Y, 34, 21)[..., None], noise(X, Y, 8, 22)[..., None]; tone, _ = cells(X, Y, 11, 9)
    pale, warm, gray, seam, moss, moss2 = pick('#f3ebdb', '#e0cfb2', '#aeb5c4', '#7f8aa4', '#7fb56c', '#4f9660')
    face = (pale * (1 - n2) + gray * n2)[:, :, None, :]; face = face * (1 - .45 * crack[..., None, None]) + seam * .45 * crack[..., None, None]; face = face * (.9 + .16 * tone[..., None, None])
    band = np.clip(np.sin(z / 9.5 + 5 * n1[..., 0][..., None]) - .55, 0, 1)[..., None]; side = np.broadcast_to(face, shape).astype(np.float32) * (1 - .22 * band)
    gx, gy = np.gradient(H); flat = np.clip(1.5 - np.hypot(gx, gy) / S, 0, 1)[..., None]; low = np.clip(1.15 - z / np.maximum(own, 1)[..., None], 0, 1)
    green = (flat * np.clip(low * 1.7, 0, 1) * (n1[..., 0][..., None] > .3))[..., None]; top = np.broadcast_to((pale * .6 + warm * .4)[None, None, None, :], shape).astype(np.float32); top = top * (1 - green) + (moss * n2[:, :, None] + moss2 * (1 - n2[:, :, None])) * green
    # pines on the ledges
    rng = np.random.default_rng(5); leaf = [pick('#2f8062', '#23664f'), pick('#3f9468', '#2f7a58')]
    good = (H > 14) & (np.hypot(gx, gy) < 1.7 * S) & (X > 0) & (X < wide); spots = np.argwhere(good); rng.shuffle(spots); taken = set(); n = 0
    for i, j in spots:
        key = (int(X[i, j] // 9), int(Y[i, j] // 9)); share = H[i, j] / max(own[i, j], 1)
        if key in taken or n > 240 or rng.random() > (.75 if share < .55 else .4 if share < .85 else .22): continue
        if abs(X[i, j] - view['pavilion'][0]) < 24 and abs(Y[i, j] - view['pavilion'][1]) < 26: continue
        taken.add(key); n += 1; lt, ls = leaf[rng.integers(0, 2)]
        for lvl, r in enumerate([2, 1, 2, 1, 1, 0] if rng.random() < .5 else [1, 1, 1, 0]):
            kk = K[i, j] + 1 + lvl
            if kk >= occ.shape[2]: break
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    if abs(a) + abs(b) <= r + (r > 1) and 0 < i + a < occ.shape[0] and 0 < j + b < occ.shape[1]: occ[i + a, j + b, kk] = True; top[i + a, j + b, kk] = lt; side[i + a, j + b, kk] = ls
        if K[i, j] < occ.shape[2]: occ[i, j, K[i, j]] = True; side[i, j, K[i, j]] = lin('#7a5a44')
    terrain('rocks', occ, top, side, i0, j0, hazy('rocks', '#2f5f96' if NIGHT else '#d5ebfb', 120, 460, .8, .75, 46), S)
    put_pavilion(view['pavilion'], X, Y, H)

def puffs(name, X, Y, i0, j0, v, items, base, haze, keep):
    """Round puffs of cloud: (x, y, z, radius) for each one."""
    C, q = np.full(X.shape, float(base)), v / math.sqrt(2)
    for cx, cy, cz, r in items:                       # only touch the columns under this puff
        si = slice(max(0, int((cx + cy - 2 * r) / q / 2) - i0 - 1), max(0, int((cx + cy + 2 * r) / q / 2) - i0 + 2)); sj = slice(max(0, int((cy - cx - 2 * r) / q / 2) - j0 - 1), max(0, int((cy - cx + 2 * r) / q / 2) - j0 + 2))
        d = r * r - ((X[si, sj] - cx) / 1.12) ** 2 - (Y[si, sj] - cy) ** 2; C[si, sj] = np.maximum(C[si, sj], np.where(d > 0, cz + .92 * np.sqrt(np.maximum(d, 0)), 0))
    C[~keep] = 0; K = np.maximum(0, np.round(C / v)).astype(int); occ = np.arange(K.max() + 2)[None, None, :] < K[..., None]; white = lin('#f3f7fc')
    shell(name, occ, lambda i, j, k, up: np.broadcast_to(white, (len(i), 3)), i0, j0, hazy(name, *haze), v)

def heap(rng, hx, hy, big):
    return [(hx + t * 74 * big, hy + rng.uniform(-13, 13), big * rng.uniform(4, 30) * max(0, 1 - abs(t)) - 4, big * rng.uniform(9, 19)) for t in rng.normal(0, .42, 26)]

def sea(wide, seed=2):
    """A sea of clouds. Everything below the peaks is under it."""
    v, far = 2.7, 600; i0, j0, X, Y = lattice(-60, wide + 60, -70, far, v); rng = np.random.default_rng(seed)
    items = [(rng.uniform(-60, wide + 60), rng.uniform(-60, far), rng.uniform(-9, 0), rng.uniform(11, 24)) for _ in range(1100)] + [p for _ in range(46) for p in heap(rng, rng.uniform(-60, wide + 60), rng.uniform(-40, far), rng.uniform(.7, 1.3))]
    puffs('sea', X, Y, i0, j0, v, items, 3, ('#3a6da6' if NIGHT else '#fdf3e2', 200, 600, .92, 0, 1), (np.abs(X - wide / 2) < wide / 2 + 56) & (Y > -66) & (Y < far - 8))

BANK = (0, -14, LONG, 74)
def bank(seed=9):
    """One long cloud that repeats, to drift past in front of the mountain."""
    v = 2.7; i0, j0, X, Y = lattice(-120, LONG + 120, -40, 50, v); rng = np.random.default_rng(seed); items = [(rng.uniform(0, LONG), rng.uniform(-22, 34), rng.uniform(-10, -2), rng.uniform(10, 20)) for _ in range(230)] + [p for _ in range(13) for p in heap(rng, rng.uniform(0, LONG), rng.uniform(-6, 24), rng.uniform(.6, 1.15))]
    items += [(x + far, *rest) for x, *rest in items for far in (LONG, -LONG) if -110 < x + far < LONG + 110]; puffs('bank', X, Y, i0, j0, v, items, 0, ('#3a6da6' if NIGHT else '#fdf3e2', 200, 600, .9, 0, 1), (np.abs(X - LONG / 2) < LONG / 2 + 100) & (Y > -36) & (Y < 46))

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

if __name__ == '__main__':
    t0 = time.time(); path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'wide'; reset()
    if NIGHT: world(SKY, .75); sun((-.35, .55, .75), '#cfe0ff', 2.2, 4); sun((.5, -.8, .5), '#8fb4ff', .5, 20)
    else: world([(0, '#fff0d6'), (.2, '#d9ecff'), (.55, '#8cc6f6'), (1, '#4c9bea')], .78); sun((-.66, -.5, .6), '#ffe2b0', 2.9, 4)
    if what == 'bank': bank(); window = BANK
    else: view = VIEWS[what]; build(view); sea(view['size'][0]); window = (0, 0, *view['size'])
    print('built', round(time.time() - t0, 1)); camera(*window, q); shoot(path, spp); print('took', round(time.time() - t0, 1))
