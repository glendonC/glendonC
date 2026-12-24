"""The moon, for the night pictures."""
import sys
from vox import *
if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); s = reset()
    world([(0.0, '#ffffff'), (0.5, '#e6efff'), (1.0, '#dfe9ff')], 0.72); sun((0.5, -0.9, 0.5), '#fff6e0', 1.6, 4)
    R, SEAS = 8.6, [((-3.2, -7.4, 3.4), 2.7), ((2.8, -7.4, -1.2), 2.2), ((-2.4, -7.6, -3.8), 1.9), ((4.2, -6.4, 4.0), 1.5), ((0.4, -8.4, 1.2), 1.1)]
    def shape(x, y, z, _):
        p = (x + 0.5, y + 0.5, z + 0.5)
        if sum(v * v for v in p) <= R * R: return '#cfd6ea' if any(sum((a - b) ** 2 for a, b in zip(p, c)) < r * r for c, r in SEAS) else '#fff8e6'
    b = Blocks().paint(((-9, 9), (-9, 9), (-9, 9)), shape)
    o = solid('moon', b, paint_material('moon', 0.9, 0.25), size=3.4, grain=0.02); o.rotation_euler[2] = math.radians(24)
    camera(-38, -38, 76, 76, q); shoot(path, spp)
