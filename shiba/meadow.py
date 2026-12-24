"""The meadow in front of the lake: a strip that repeats every LONG units. The dog's track is at y = 0 and z = 0."""
from land import *
BASE = 8                                   # layers of ground below the track
NEAR, FAR = -330, 250
STRIP = (0, -62, LONG, 170)                # left, bottom, width, height

def meadow():
    a = np.arange(-70, int(A) + 70); b0, b1 = int(NEAR / 2.5), int(FAR / 2.5)
    i0, i1 = (a[0] + b0) // 2 - 1, (a[-1] + b1) // 2 + 2
    j0, j1 = (b0 - a[-1]) // 2 - 1, (b1 - a[0]) // 2 + 2
    gi, gj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing='ij')
    X, Y = (gi - gj) * 2.5, (gi + gj + 1) * 2.5
    pick = lambda *c: np.array([lin(h) for h in c])
    edge = FAR - 40 + (noise(X, Y * 0, 170, 60) - 0.5) * 60 + (noise(X, Y * 0, 40, 61) - 0.5) * 18
    inside = (X >= -170) & (X <= LONG + 170) & (Y >= NEAR) & (Y <= edge)
    n1, n2, n3 = noise(X, Y, 130, 51), noise(X, Y, 44, 52), noise(X, Y, 9, 53)
    off = np.clip((np.abs(Y + 6) - 46) / 60, 0, 1)                                     # flat where the dog runs
    H = off * np.where(Y > 0, 0.45, 1) * (9 * (n1 - 0.35) + 5 * (n2 - 0.5)) + np.clip((Y - 70) / 120, 0, 1) * 7
    H *= np.clip((edge - Y) / 26, 0.0, 1)
    K = np.where(inside, np.maximum(2, BASE + np.round(H / V)), 0).astype(int)
    tall = K.max() + 26; k = np.arange(tall)[None, None, :]
    occ = k < K[..., None]
    g1, g2, g3, deep = pick('#8ed168', '#6fc062', '#b3e07c', '#4f9f58')
    mix = np.clip(n2 * 1.3 - 0.15, 0, 1)[..., None]
    color = g1 * mix + g2 * (1 - mix); sunny = np.clip((n3 - 0.66) * 6, 0, 1)[..., None]; color = color * (1 - sunny) + g3 * sunny
    top = np.broadcast_to(color[:, :, None, :], occ.shape + (3,)).copy(); side = np.broadcast_to((color * 0.55 + deep * 0.45)[:, :, None, :], occ.shape + (3,)).copy()
    per = int(A) // 2; rng = np.random.default_rng(14)
    def put(i, j, k_, c, c2=None):
        for shift in (-per, 0, per):
            ii, jj = i + shift, j - shift
            if 0 < ii < occ.shape[0] - 1 and 0 < jj < occ.shape[1] - 1 and 0 <= k_ < tall: occ[ii, jj, k_] = True; top[ii, jj, k_] = c; side[ii, jj, k_] = c * 0.93 if c2 is None else c2
    free = lambda lo, hi: np.argwhere(inside & (X >= 0) & (X < LONG) & (Y > lo) & (Y < hi) & (Y < edge - 14))
    # stones
    stone = pick('#b9c6d2', '#9fb0c0', '#cfd8de'); spots = np.concatenate([free(66, 230), free(-300, -90)]); rng.shuffle(spots)
    for i, j in spots[:15]:
        r = rng.uniform(1.6, 4.2); c = stone[rng.integers(0, 3)]
        for di in range(-5, 6):
            for dj in range(-5, 6):
                for lvl in range(0, 6):
                    if di * di + dj * dj + (lvl * 1.35) ** 2 <= r * r: put(i + di, j + dj, K[i, j] + lvl, c * rng.uniform(0.95, 1.05))
    # tufts of grass, and flowers in patches
    spots = np.concatenate([free(44, 210), free(-320, -40)]); rng.shuffle(spots)
    for i, j in spots[:300]:
        c = [g2 * 0.9, g1, g3][rng.integers(0, 3)]
        for lvl in range(rng.integers(1, 3)): put(i, j, K[i, j] + lvl, c * (0.9 + 0.12 * lvl))
    petals = pick('#ffffff', '#ffe05c', '#ffffff', '#ffffff', '#ffe05c'); n = 0
    for i, j in spots[300:]:
        x, y = X[i, j], Y[i, j]
        if n >= 130: break
        if noise(np.array(x), np.array(y), 75, 71) < 0.56: continue
        n += 1; h = 1; c = petals[int(noise(np.array(x), np.array(y), 150, 72) * 5) % 5] if rng.random() < 0.8 else petals[rng.integers(0, 5)]
        for lvl in range(h): put(i, j, K[i, j] + lvl, g2 * 0.85)
        put(i, j, K[i, j] + h, lin('#ffc93c') if y < 60 else c)
        if y < 60:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)): put(i + di, j + dj, K[i, j] + h, c, c)
    return occ, top, side, i0, j0

if __name__ == '__main__':
    t0 = time.time(); s = reset()
    world(SKY, 0.95); sun(SUN, *(('#cfe0ff', 1.35, 3) if NIGHT else ('#ffeecb', 2.9, 5)))
    occ, top, side, i0, j0 = meadow()
    o = terrain('meadow', occ, top, side, i0, j0, paint_material('meadow', 0.9, 0)); o.location.z = -BASE * V
    print('built', round(time.time() - t0, 1), occ.shape)
    q = float(sys.argv[2]); left, bottom, wide, high = STRIP
    if len(sys.argv) > 5: left, wide = int(sys.argv[4]), int(sys.argv[5])
    camera(left, bottom, wide, high, q); shoot(sys.argv[1], int(sys.argv[3])); print('took', round(time.time() - t0, 1))
