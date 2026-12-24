"""Crystals that grow out of the mirror water. Each is rendered twice: as we see it, and as its reflection sees it."""
import sys
from vox import *
SIZE, BOX = 2.6, (-80, -16, 160, 176)      # size of a block; left, bottom, width, height of each picture

def cluster(seed, count, big):
    rng = np.random.default_rng(seed); rods = []
    for n in range(count):
        lean, ang = (0.0, 0) if n == 0 else (0.18 + 0.4 * n / count, 2.4 * n + rng.uniform(-0.3, 0.3))
        d = np.array([math.sin(lean) * math.cos(ang), math.sin(lean) * math.sin(ang), math.cos(lean)]); long = big * (1 if n == 0 else rng.uniform(0.42, 0.78)); r = big * (0.15 if n == 0 else rng.uniform(0.085, 0.12))
        rods.append((np.array([d[0], d[1], 0]) * rng.uniform(2, 6), d, long, max(1.6, r), ['#4fd9d2', '#2fb9d2', '#a8f3ec', '#7be7e0'][rng.integers(0, 4)]))
    def shape(x, y, z, _):
        p = np.array([x + 0.5, y + 0.5, z + 0.5])
        for o, d, long, r, c in rods:
            q = p - o; t = q @ d
            if -3 < t < long:
                e = q - t * d
                if max(abs(e[0]), abs(e[1]), 0.62 * (abs(e[0]) + abs(e[1]))) < r * min(1, (long - t) / (r * 2.6) + 0.1): return c
    n = int(big * 0.75) + 3
    return Blocks().paint(((-n, n), (-n, n), (0, int(big) + 3)), shape)

if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    for i, (seed, count, big) in enumerate([(4, 7, 50), (9, 6, 34), (2, 4, 20)]):
        s = reset(); world(*((SKY, 1.0) if NIGHT else ([(0.0, '#ffe6bd'), (0.2, '#ffefd6'), (0.5, '#b5d9f6'), (1.0, '#6fb2ee')], 0.95))); sun((-0.5, -0.75, 0.72), *(('#cfe0ff', 1.2, 4) if NIGHT else ('#ffe4b8', 2.2, 6)))
        o = solid('gem', cluster(seed, count, big), paint_material('gem', 0.22, 0.12 * SIZE, emit=0.7 if NIGHT else 0.12), size=SIZE, grain=0.02); o.rotation_euler[2] = math.radians(35)
        for tag, tilt in (('', PITCH), ('-m', -PITCH)): camera(*BOX, q, pitch=tilt); shoot(path.replace('#', f'{i}{tag}'), spp)
