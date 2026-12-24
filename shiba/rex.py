"""The skull of a T-rex, drawn from the side and then built out of blocks. It looks to the left. Its snout is at x = 0 and the back
of its head at x = 100, its chin is at z = 0. Run it alone for a flat picture: rex.py out.png"""
import math
import numpy as np

UPPER = [(3, 40), (.5, 45), (0, 52), (2.5, 59), (8, 64.5), (16, 67.5), (25, 68.5), (34, 70), (42, 72.5), (47, 77), (52, 82), (57, 83), (62, 80.5), (67, 82), (72, 83), (78, 80), (85, 78), (92, 79.5), (97, 76), (98.5, 69), (96, 61), (93.5, 53), (93, 45),
         (94, 38), (91, 33.5), (85, 34), (81, 38), (75, 40.5), (68, 39), (60, 40), (52, 40.5), (44, 38.5), (36, 36), (28, 34.5), (20, 34.5), (12, 36), (6, 38.5)]
LOWER = [(90, 33), (84, 32), (77, 29.5), (69, 26), (60, 22), (50, 18.5), (40, 15.8), (28, 14), (17, 13.6), (9, 15), (5, 13), (4.5, 7.5), (8, 2.5), (16, 0), (29, .5), (42, 2.5), (54, 6), (65, 10), (75, 15), (84, 20.5), (92, 25.5), (95, 30), (94, 34)]
HOLES = [('nose', [(5.5, 53.5), (7.5, 58), (12, 60.5), (17, 60.5), (17.5, 57), (13, 53.5), (8.5, 52)]),
         ('cheek', [(31, 50), (34.5, 59.5), (41, 64.5), (48, 64), (49.5, 56), (46, 49.5), (38, 46.8)]),
         ('eye', [(53, 66), (54.5, 72), (59.5, 75), (65.5, 73.5), (68.5, 68), (67, 61.5), (64, 55), (61.5, 49), (59, 48.5), (57, 54.5), (54, 60.5)]),
         ('temple', [(75.5, 70), (80, 72.5), (86, 71), (87.5, 63), (86.5, 54), (84, 46.5), (80, 45.5), (77.5, 51), (77.5, 59)]),
         ('spot', [(23, 56), (24.5, 58.6), (27.3, 58), (27.6, 55), (25, 53.6)])]
JAW_HOLE = [(62, 14.5), (65, 17.8), (71, 20.5), (73.5, 19.5), (71, 16.2), (66, 13.8)]
JOINT = (90, 32.5)                                    # the lower jaw turns around this point

def edge(points, x, top):
    """The highest or lowest crossing of an outline with a vertical line."""
    zs = [z0 + (z1 - z0) * (x - x0) / (x1 - x0) for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]) if (x0 - x) * (x1 - x) <= 0 and x0 != x1]; return max(zs) if top else min(zs)

def teeth():
    """(points, belongs to the upper jaw) for every tooth: thick curved cones that point back a little."""
    out = []
    for x, long, w in ((5.6, 5.5, 3.6), (11.2, 9.5, 5), (18, 12.5, 5.8), (25, 11.5, 5.6), (31.8, 10, 5.2), (38, 8, 4.8), (43.6, 6, 4)):
        z = edge(UPPER, x, False) + 1.5; out.append(([(x - w / 2, z), (x + w / 2, z), (x + w / 2 + .6, z - long * .5), (x + 1.9, z - long - 1.4), (x + .5, z - long - 1.4), (x - w / 2 + .3, z - long * .5)], True))
    for x, long, w in ((14.4, 7.5, 4.6), (21.4, 8.6, 5), (28.4, 8, 4.8), (35, 6.8, 4.5), (41, 5.4, 4)):
        z = edge(LOWER, x, True) - 1.5; out.append(([(x - w / 2, z), (x + w / 2, z), (x + w / 2 + .3, z + long * .5), (x + 1.5, z + long + 1), (x + .1, z + long + 1), (x - w / 2 + .3, z + long * .5)], False))
    return out

def turned(points, angle, around=JOINT):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle)); return [(around[0] + (x - around[0]) * c - (z - around[1]) * s, around[1] + (x - around[0]) * s + (z - around[1]) * c) for x, z in points]

def smooth(points, times=2):
    """Rounds the corners of an outline."""
    for _ in range(times): points = [p for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]) for p in ((.75 * x0 + .25 * x1, .75 * z0 + .25 * z1), (.25 * x0 + .75 * x1, .25 * z0 + .75 * z1))]
    return points

def drawing(cell, jaw=0):
    """Which cells are bone, seen from the side. cell: size of one, jaw: how far it is open, in degrees. Returns what (0 nothing, 1 upper, 2 upper teeth, 3 lower, 4 lower teeth, 5 a hole you look into) as [x, z], and where cell 0, 0 is."""
    from PIL import Image, ImageDraw
    fine = 6; x0, z0, x1, z1 = -3, -16, 103, 88; nx, nz = math.ceil((x1 - x0) / cell), math.ceil((z1 - z0) / cell); k = fine / cell
    def raster(points): im = Image.new('L', (nx * fine, nz * fine)); ImageDraw.Draw(im).polygon([((x - x0) * k, (z - z0) * k) for x, z in points], fill=255); return np.asarray(im, float).reshape(nz, fine, nx, fine).mean((1, 3)).T / 255
    out = np.zeros((nx, nz), int); up, low = raster(smooth(UPPER)) >= .5, raster(smooth(turned(LOWER, jaw))) >= .5
    for points, upper in teeth():
        if not upper: out[(raster(turned(points, jaw)) >= .42)] = 4
    out[low] = 3; out[raster(smooth(turned(JAW_HOLE, jaw))) >= .5] = 5
    for points, upper in teeth():
        if upper: out[raster(points) >= .42] = 2
    out[up] = 1
    for _, points in HOLES: out[raster(smooth(points)) >= .5] = 5
    return out, (x0, z0)

def width(x, z):
    """Half of how wide the skull is at this spot: narrow at the snout, wide at the cheeks, and round toward the top."""
    w = np.interp(x, (-3, 3, 12, 30, 48, 62, 80, 94, 103), (3.5, 7, 9.5, 11, 14, 19, 22, 18, 13)); return w * np.sqrt(np.clip(1 - np.clip((z - 52) / 42, 0, .92) ** 2 * .75, .1, 1))

def model(cell, jaw=0):
    """The skull in blocks, as {(i, j, k): kind} for the head and for the lower jaw. j = 0 is the middle, below 0 is the side we look at. i and k as in drawing()."""
    d, (x0, z0) = drawing(cell, jaw); nx, nz = d.shape; head, low = {}, {}
    for (i, k), what in np.ndenumerate(d):
        if not what: continue
        x, z = x0 + (i + .5) * cell, z0 + (k + .5) * cell; below = what in (3, 4) or (what == 5 and z < 27); out = low if below else head; w = max(2, int(round(width(x, z) * (.84 if below else 1) / cell))); thick = 2 if what in (2, 4) else 3
        if what == 5:                                 # a hole: its inside is dark
            for j in range(-w + 3, w - 2): out[(i, j, k)] = 5
            continue
        whole = {2: (2,), 4: (4,)}.get(what, (1, 5) if not below else (3, 5)); closed = what in (1, 3) and any(i - a < 0 or d[i - a, k] == 0 for a in (1, 2)) and x < 30           # the front is closed ...
        roof = what == 1 and any(k + a >= nz or d[i, k + a] == 0 for a in (1, 2)) and z > 55; floor = what == 3 and x < 16                                                     # ... and so are the top of the head and the chin
        for j in range(-w, w + 1):
            if (closed or roof or floor or abs(j) > w - thick) and not (what in (2, 4) and j > 0): out[(i, j, k)] = what          # the far teeth are still in the rock
    return head, low, (x0, z0)

if __name__ == '__main__':
    import sys
    from PIL import Image
    colors = {0: '#14708f', 1: '#fff2d4', 2: '#ffffff', 3: '#f3e0b8', 4: '#fff8ea', 5: '#0b3a4e'}; big = Image.new('RGB', (1500, 1000), '#14708f'); at = 20
    for cell, px, jaw in ((1.6, 3.6, 0), (1.6, 3.6, 9), (1.3, 3.0, 0)):
        d, _ = drawing(cell, jaw); im = Image.new('RGB', d.shape, '#14708f'); [im.putpixel((i, d.shape[1] - 1 - k), tuple(int(colors[int(v)][c:c + 2], 16) for c in (1, 3, 5))) for (i, k), v in np.ndenumerate(d)]
        show = im.resize((round(im.width * px * 2), round(im.height * px * 2)), Image.NEAREST); big.paste(show, (at, 20)); at += show.width + 10; print(d.shape, (d > 0).sum())
    big.crop((0, 0, 1500, 520)).save(sys.argv[1])
