"""The moon behind Seorak at night: a golden harvest moon. Look closely: there is a rabbit on it, pounding rice cake, as the story goes in Korea.
Usage: moon.py out.png scale samples"""
import sys
from vox import *
R, SIZE = 20.4, 4.3                     # radius in blocks, and the size of a block
MOON = (-92, -92, 184, 184)             # left, bottom, width, height from its middle

def rabbit(x, z):
    """Is this spot part of the picture on the moon?"""
    def oval(cx, cz, rx, rz, tilt=0): t = math.radians(tilt); a, b = x - cx, z - cz; u, v = a * math.cos(t) + b * math.sin(t), -a * math.sin(t) + b * math.cos(t); return (u / rx) ** 2 + (v / rz) ** 2 <= 1
    def rod(x0, z0, x1, z1, r): dx, dz = x1 - x0, z1 - z0; s = max(0, min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz))); return math.hypot(x - x0 - s * dx, z - z0 - s * dz) <= r
    ears = oval(-7.4, 10, 1.55, 4.6, 14) or oval(-3.6, 10.6, 1.55, 4.6, -4); body = oval(-5, 4, 3.7, 3.1) or oval(-7, -4.6, 5, 6.4) or oval(-4.6, -10.6, 4.6, 1.7) or oval(-12.4, -6.6, 1.8, 1.8)
    pestle = rod(-4, -1.5, 3, 1.8, 1.25) or rod(3.4, 9.6, 6.6, -4, .95) or rod(3.2, 10.4, 3.9, 7.4, 1.8); mortar = -12.4 <= z <= -4.6 and abs(x - 7) <= 2.1 + .24 * abs(z + 8.6) ** 1.35
    return ears or body or pestle or mortar

if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); s = reset()
    world([(0.0, '#fff3d8'), (0.5, '#fff1d2'), (1.0, '#ffe9c0')], 0.8); sun((-0.5, -0.9, 0.6), '#fff4d8', 1.3, 6); n = int(R) + 2
    craters = [((12.5, 11.5), 3.0), ((14.2, 2.0), 1.9), ((8.4, 15.0), 1.6), ((-14.5, 6.5), 1.9), ((1.5, -16.2), 2.2), ((-1.0, -7.0), 0)]
    def shape(x, y, z, _):
        p = (x + .5, y + .5, z + .5)
        return '#e9c27c' if p[1] < 0 and rabbit(p[0], p[2]) else '#f4d798' if p[1] < 0 and any(math.hypot(p[0] - a, p[2] - b) < r for (a, b), r in craters) else '#ffeabb'
    b = Blocks()                                       # flat with a rounded rim, so no steps cut through the picture
    for x in range(-n, n):
        for z in range(-n, n):
            far = (x + .5) ** 2 + (z + .5) ** 2
            if far < R * R: b.fill((x, x), (-2 if far < (R - 1.5) ** 2 else -1, 0), (z, z), shape(x, -1, z, None))
    o = solid('moon', b, paint_material('moon', .9, .2), size=SIZE, grain=.015); camera(*MOON, q, pitch=0); shoot(path, spp)
