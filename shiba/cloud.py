"""Four clouds."""
import sys
from land import *
def cloud(seed, wide, tall):
    rng = np.random.default_rng(seed); q = V / math.sqrt(2)
    n = int(wide / 2.5) + 40; h = int(tall * 1.5 / V) + 4
    gi, gj, gk = np.meshgrid(np.arange(-n // 2, n // 2), np.arange(-n // 2, n // 2), np.arange(h), indexing='ij')
    X, Y, Z = (gi - gj) * q, (gi + gj + 1) * q, gk * V
    occ = np.zeros(X.shape, bool)
    for i in range(16):
        t = rng.uniform(-1, 1); r = tall * rng.uniform(0.28, 0.62) * (1 - 0.62 * abs(t) ** 1.6)
        x, y, z = t * wide * 0.44, rng.uniform(-12, 12), r * rng.uniform(0.15, 0.75)
        occ |= ((X - x) / 1.25) ** 2 + (Y - y) ** 2 + ((Z - z) / 0.92) ** 2 < r * r
    white = np.broadcast_to(lin('#ffffff'), occ.shape + (3,))
    return occ, white, white, -n // 2, -n // 2
if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); s = reset()
    world(*((SKY, 0.8) if NIGHT else ([(0.0, '#fff3da'), (0.15, '#e6f3ff'), (0.5, '#b9dcfb'), (1.0, '#8fc4f5')], 0.85))); sun(SUN, *(('#c6d8ff', 0.8, 10) if NIGHT else ('#fff2d8', 2.1, 10)))
    m = paint_material('cloud', 1, 0)
    for i, (seed, w, t) in enumerate([(3, 300, 92), (11, 220, 66), (5, 160, 50), (21, 250, 60)]):
        o = terrain(f'c{i}', *cloud(seed, w, t), m); o.location = (i * 400, 0, 0)
    for i, (seed, w, t) in enumerate([(3, 300, 92), (11, 220, 66), (5, 160, 50), (21, 250, 60)]):
        camera(i * 400 - w / 2 - 14, -26, w + 28, t * 1.35 + 30, q); shoot(path.replace('#', str(i)), spp)
