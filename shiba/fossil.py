"""The skeleton in the wall of the cave, drawn cell by cell. The back of its skull is at x = 0, its spine at z = 0."""
import math

SKULL = '''
.......##########.................
.....###############..............
....####################..........
...##########################.....
..#####....#####....###########...
..####......###......######..###..
.#####......###......######..####.
.#####......####....#############.
..#####....######################.
..###############################.
...##############################.
...###.#########################..
...##....###.####.####.####.###...
...##.....#...##...##...##...#....
...##.........#....#....#.........
...###............................
....##.........#....#....#...#....
....###.......##...##...##..##....
.....###...#####################..
.....###########################..
......#########################...
........####################......'''.strip('\n').split('\n')
JAW = 14                                    # the row where the lower jaw starts

def bones(tail=100):
    """{(x, z): shade} for every cell of bone."""
    out = {}
    def dot(x, z, r, tone):
        for i in range(math.floor(x - r), math.ceil(x + r) + 1):
            for k in range(math.floor(z - r), math.ceil(z + r) + 1):
                if math.hypot(i - x, k - z) <= r: out[(i, k)] = max(out.get((i, k), 0), tone)
    def line(points, r0, r1, tone):
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            n = max(2, int(3 * math.hypot(x1 - x0, z1 - z0)))
            for s in range(n + 1): t = s / n; dot(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, r0 + (r1 - r0) * t, tone)
    for r, row in enumerate(SKULL):
        for i, c in enumerate(row):
            if c == '#': out[(i, 9 - r)] = 1.0 if r < JAW else .94
    spine = lambda x: 1.5 - 3.2 * math.sin(min(1, -x / 26) * math.pi) + 2.2 * math.sin(max(0, -x - 26) / 70 * math.pi * .9)         # x is below 0, left of the skull
    x = -3.0
    while x > -tail:                                                                                         # one piece of the spine after the other, each with a spike on its back
        far = -x / tail; r = 1.75 - .95 * far; dot(x, spine(x), r, 1.0); line([(x, spine(x) + r), (x - 1.2, spine(x) + r + 2.6 * (1 - far) + .6)], .55, .5, .92); x -= 2 * r + 1.05
    for i, x0 in enumerate(range(-20, -53, -6)):                                                              # ribs
        long, z = [9.5, 12, 13, 12.5, 11, 8.5][i], spine(x0) - 2; line([(x0 + 2.6 * math.sin(t * 2.5), z - long * t) for t in (0, .2, .4, .6, .8, 1)], .95, .6, .97)
    z = spine(-15); line([(-15, z - 7), (-11.5, z - 11)], .9, .7, .97); line([(-11.5, z - 11), (-7, z - 9.6)], .7, .6, .97); line([(-7, z - 9.6), (-5, z - 8.4)], .5, .4, .97); line([(-7, z - 9.6), (-4.8, z - 10.6)], .5, .4, .97)      # the tiny arm
    z = spine(-60); line([(-60, z), (-64, z - 4.5), (-69, z - 6)], 1.5, .9, .97)                                 # hip, and two legs in mid-step
    line([(-60, z - 1), (-55, z - 8.5)], 1.7, 1.2, 1.0); line([(-55, z - 8.5), (-59.5, z - 15)], 1.1, .8, .97); line([(-59.5, z - 15), (-54.5, z - 17)], .8, .6, .97)
    line([(-61, z - 1), (-66, z - 9)], 1.3, 1.0, .9); line([(-66, z - 9), (-73, z - 12.5)], .9, .7, .9); line([(-73, z - 12.5), (-71.5, z - 16.5)], .7, .5, .9)
    return out

def hollows():
    """The cells inside the skull that are not bone: the eyes, the nose and the open mouth."""
    out = set()
    for i in range(len(SKULL[0])):
        solid = [r for r, row in enumerate(SKULL) if row[i] == '#']; out |= {(i, 9 - r) for r in range(solid[0], solid[-1]) if SKULL[r][i] != '#'} if solid else set()
    return out

if __name__ == '__main__':
    from PIL import Image
    b = bones(); xs = [x for x, _ in b]; zs = [z for _, z in b]; w, h = max(xs) - min(xs) + 5, max(zs) - min(zs) + 5; im = Image.new('RGB', (w, h), '#1a7a96')
    for x, z in hollows(): im.putpixel((x - min(xs) + 2, max(zs) - z + 2), (10, 62, 82))
    for (x, z), t in b.items(): im.putpixel((x - min(xs) + 2, max(zs) - z + 2), tuple(int(v * t) for v in (255, 238, 205)))
    im.resize((w * 9, h * 9), Image.NEAREST).save('look/bones.png'); print(w, h, len(b))
