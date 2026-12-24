"""What the shiba lands on: bars that measure how well it did, and boxes that show each step it took.
Every one is measured from the middle of its top. Usage: boxes.py folder scale samples [name...]"""
import sys
from vox import *
B, TURN = 6.2, 24                                               # size of a block, and the same turn as the names
W, D, TALL = 17, 14, 26                                         # deep enough for four paws; a bar is TALL blocks high
HIGH = {'prompt': 12, 'code': 13, 'look': 14, 'bone': 14}        # the boxes stand in the water, so each has its own height
BAR, BOX, TUFT = (-72, -172, 144, 188), (-72, -100, 144, 116), (-34, -8, 68, 30)      # left, bottom, width, height

ICONS = {
  'check':  ['........##', '.......###', '......###.', '##...###..', '###.###...', '.#####....', '..###.....'],
  'cross':  ['##...##', '###.###', '.#####.', '..###..', '.#####.', '###.###', '##...##'],
  'prompt': ['##.......', '.##......', '..##.....', '...##....', '..##.....', '.##......', '##...####'],
  'code':   ['...#.....#.#...', '..##....##.##..', '.##....##...##.', '##.....#.....##', '.##...##....##.', '..##.##....##..', '...#.#.....#...'],
  'bone':   ['.##.....##.', '####...####', '###########', '.#########.', '###########', '####...####', '.##.....##.'],
  'look':   ['.####....', '##..##...', '#....#...', '#....#...', '##..##...', '.######..', '.....###.', '......###', '.......##'] }

def box(w, d, h, face, side, rim, ink=None, icon=None):
    art = ICONS.get(icon, []); iw, ih = (len(art[0]), len(art)) if art else (0, 0); left, top = (w - iw) // 2, 2 if h > 14 else (h - ih) // 2
    m = Blocks()
    def paint(x, y, z, _):
        if min(x, w - 1 - x) + min(y, d - 1 - y) < 1: return None                     # round the corners a little
        row = h - 1 - z - top; mark = 0 <= row < ih and 0 <= x - left < iw and art[row][x - left] == '#'
        edge = z in (0, h - 1) or x < 1 or x > w - 2
        return (ink if mark else rim if edge else face, rim if z == h - 1 else side)
    return m.paint(((0, w), (0, d), (0, h)), paint)

GREEN, RED = ('#2fbf73', '#249a5d', '#62dd9b', '#ffffff'), ('#ef5540', '#c93f2d', '#ff8469', '#ffffff')
WHITE, TREAT = ('#e9eef6', '#c4d5e8', '#fbfdff'), ('#f8a823', '#d9850f', '#ffc862', '#ffffff')
STEPS = {'prompt': (*WHITE, '#1f4a86'), 'code': (*WHITE, '#1f78d1'), 'look': (*WHITE, '#0f9a94'), 'bone': TREAT}

def put(blocks, w, d, h, name='box', rough=0.5, emit=0.0):
    o = solid(name, blocks, paint_material(name, rough, 0.16 * B, emit=emit), (w / 2, d / 2, h), B, grain=0.05); o.rotation_euler[2] = math.radians(TURN); return o

def light(moon=False):
    """By night the bars of Seorak get their light from the moon, which is on the left, and the boxes of Salidium from a lantern on the right."""
    world(*((SKY, 1.05) if NIGHT else ([(0.0, '#ffffff'), (0.25, '#e8f3ff'), (1.0, '#a9d2f7')], 0.78))); sun((-0.6, -0.62, 0.8) if NIGHT and moon else (0.42, -0.8, 0.9), *(('#ffe6c6', 1.9 if moon else 1.7, 8) if NIGHT else ('#fff3dc', 1.85, 8)))

if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); only = sys.argv[4:]
    glow = 0.35 if NIGHT else 0.0; shine = 0.6 if NIGHT else 0.0          # so the marks on the bars stay bright
    def shot(name, window, tilts=(('', PITCH),)):
        for tag, tilt in tilts: camera(*window, q, pitch=tilt); shoot(f'{path}/{name}{tag}.png', spp)
    want = lambda name: not only or name in only
    for name, colors, icon in (('good', GREEN, 'check'), ('bad', RED, 'cross')):
        if want(name): reset(); light(True); put(box(W, D, TALL, *colors, icon), W, D, TALL, emit=shine); shot('bar-' + name, BAR)
    if want('pad'): reset(); light(True); put(box(W, D, 2, '#eaf0f7', '#bfd0e0', '#fbfdff'), W, D, 2, emit=shine); shot('bar-pad', BAR)
    for name, colors in STEPS.items():
        if want(name): reset(); light(); put(box(W, D, HIGH[name], *colors, name), W, D, HIGH[name], emit=glow); shot('step-' + name, BOX, (('', PITCH), ('-m', -PITCH)))
    for n_, flowers in enumerate((((-6, -2), (3, -3), (7, 0)), ((-3, -3), (5, -1)), ((1, -2), (8, -2), (-7, 0)))):
        if not want('tuft'): break
        reset(); world(SKY, 0.95); sun(SUN, *(('#cfe0ff', 1.35, 3) if NIGHT else ('#ffeecb', 2.9, 5))); rng = np.random.default_rng(3 + 7 * n_); b = Blocks()
        for _ in range(26):
            x, y, h = rng.integers(-8, 9), rng.integers(-2, 3), rng.integers(1, 5)
            for z in range(h): b.set(int(x), int(y), z, ['#6fc062', '#8ed168', '#b3e07c'][min(2, int(rng.integers(0, 2)) + z // 2)])
        for x, y in flowers:
            b.set(x, y, 3, '#ffc93c')
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)): b.set(x + a, y + c, 3, '#ffffff')
        solid('tuft', b, paint_material('tuft', 0.9, 0), size=2.9, grain=0.04).rotation_euler[2] = math.radians(45); shot(f'tuft{n_}', TUFT)
