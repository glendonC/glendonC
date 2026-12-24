"""Builds one animated card for each project. The shiba is in all of them, doing something different in each.

To add a project: add a line to CARDS, run make.sh, and add its paragraph to the README. A scene of its own is one more function
like climb or trail, listed in SCENES. Everything moves with CSS, because a README can't run code.
Usage: cards.py [folder] [day] [night] [wide] [phone]"""
import sys, io, json, math, base64
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).resolve().parent
FONT = TTFont(HERE / 'ChakraPetch-SemiBold.ttf')

CARDS = [dict(file='seorak', name='SEORAK', line='Agent performance', scene='climb'),
         dict(file='salidium', name='SALIDIUM', line='Agent understanding', scene='trail')]

WIDE = dict(w=846, h=400, r=16, sign=(44, 92), size=20.5, moon=(316, 139, .7))   # a computer. moon: middle, and how big
PHONE = dict(w=470, h=500, r=23, sign=(30, 96), size=22, moon=(150, 206, .62))     # a phone, where this is shrunk to about 324 pixels

SLANT, PITCH = math.radians(24), math.radians(10)
PLANE = f'{math.cos(SLANT):.4f} {-math.sin(SLANT) * math.sin(PITCH):.4f} 0 {math.cos(PITCH):.4f}'  # the name stands on this plane, and so do the words under it

def n(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

# ---- pictures ------------------------------------------------------------------------------------------------------------

def data(im, quality):
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=quality, alpha_quality=88, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

def load(O, name, k=1):
    im = Image.open(O / f'{name}.png').convert('RGBA')
    if O.name == 'night' and name[:4] in ('hop-', 'face'):                                                       # moonlight alone turns orange fur olive, so half of its color comes from the day
        a, b = (np.asarray(i, float) for i in (ImageEnhance.Brightness(im).enhance(1.22), Image.open(O.parent / 'day' / f'{name}.png').convert('RGBA'))); a = a.copy(); a[..., :3] = a[..., :3] * .5 + b[..., :3] * (.37, .395, .46); im = Image.fromarray(a.clip(0, 255).round().astype(np.uint8), 'RGBA')
    return im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

def wrap(im, px):
    """Adds a bit of the other end to both ends, so two copies side by side show no seam."""
    a = np.asarray(im); return Image.fromarray(np.concatenate([a[:, -px:], a, a[:, :px]], 1))

def sunken(im, water, share=.4, fade=.75):
    """How a picture looks as a reflection: some of the water's color in it, and fainter further down."""
    a = np.asarray(im, float).copy(); rows = np.where(a[..., 3].max(1) > 5)[0]; down = np.clip((np.arange(len(a)) - rows[0]) / (rows[-1] - rows[0]), 0, 1)[:, None]
    a[..., :3] = a[..., :3] * (1 - share) + np.array([int(water[i:i + 2], 16) for i in (1, 3, 5)]) * share; a[..., 3] *= 1 - fade * np.clip(down * 1.25 - .25, 0, 1); return Image.fromarray(a.clip(0, 255).round().astype(np.uint8), 'RGBA')

def image(im, name, x, y, w, h, quality=80):
    return f'<image x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" preserveAspectRatio="none" href="{data(im, quality)}"/>'

def trim(ims, k):
    """The smallest window that shows everything in all of these pictures."""
    al = np.max([np.asarray(f.getchannel('A')) for f in ims], 0); ys, xs = np.where(al > 5)
    x0, y0 = int(xs.min()) // 8 * 8, int(ys.min()) // 8 * 8; return x0, y0, min(al.shape[1], int(xs.max()) + 9), min(al.shape[0], int(ys.max()) + 9)

def still(im, name, box, quality=80):
    """One piece of a model. box: left, bottom, width, height from the point where it stands."""
    left, bottom, w, h = box; k = im.width / w; x0, y0, x1, y1 = trim([im], k)
    return image(im.crop((x0, y0, x1, y1)), name, left + x0 / k, -(bottom + h) + y0 / k, (x1 - x0) / k, (y1 - y0) / k, quality)

def reel(frames, name, box, cols, quality=80):
    """Several pictures of the same thing on one sheet, shown one at a time through a window."""
    left, bottom, w, h = box; k = frames[0].width / w; x0, y0, x1, y1 = trim(frames, k); fw, fh = x1 - x0, y1 - y0
    sheet = Image.new('RGBA', (fw * cols, fh * math.ceil(len(frames) / cols)))
    for i, f in enumerate(frames): sheet.paste(f.crop((x0, y0, x1, y1)), (i % cols * fw, i // cols * fh))
    W, H = fw / k, fh / k; spots = [(-(i % cols) * W, -(i // cols) * H) for i in range(len(frames))]
    return (f'<svg x="{n(left + x0 / k)}" y="{n(-(bottom + h) + y0 / k)}" width="{n(W)}" height="{n(H)}" viewBox="0 0 {n(W)} {n(H)}" overflow="hidden"><g class="{name}">'
            + image(sheet, name, 0, 0, sheet.width / k, sheet.height / k, quality) + '</g></svg>', spots)

def play(name, spots, order, seconds):
    """Play a reel. order is a list of (time, picture)."""
    keys = ''.join(f'{100 * t / seconds:.3f}%{{transform:translate({n(spots[i][0])}px,{n(spots[i][1])}px)}}' for t, i in order)
    return f'.{name}{{animation:{name} {seconds:g}s step-end infinite}}@keyframes {name}{{{keys}}}'

# ---- shared parts --------------------------------------------------------------------------------------------------------

def stops(*s): return ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else '') + '/>' for o, c, *a in s)
def down(id_, *s): return f'<linearGradient id="{id_}" x2="0" y2="1">{stops(*s)}</linearGradient>'

def words(text, size):
    glyphs, cmap, k, x, d = FONT.getGlyphSet(), FONT.getBestCmap(), size / FONT['head'].unitsPerEm, 0, ''
    for ch in text:
        g = glyphs[cmap[ord(ch)]]; pen = SVGPathPen(glyphs, ntos=n); g.draw(TransformPen(pen, (k, 0, 0, -k, x, 0))); d += pen.getCommands(); x += g.width * k
    return d

def sign(O, v, card, ink):
    """The project's name, and what it does right under it. Both stand on the same slanted plane."""
    im = load(O, f't-{card["name"].lower().replace(" ", "-")}'); k = min(1, 290 / (im.width / 3)); w, h = im.width / 3 * k, im.height / 3 * k; d = words(card['line'], v['size'])      # a long name gets smaller
    return (f'<g transform="translate({v["sign"][0]} {v["sign"][1]})">{image(im, "title", -10 * k, 6 * k - h, w, h, 88)}'
            f'<g transform="matrix({PLANE} 1 {n(v["size"] * 1.38)})"><path fill="{ink}" fill-opacity=".55" d="{d}" transform="translate(.9 1.5)"/><path fill="#fff" d="{d}"/></g></g>')

def page(v, style, defs, body):
    W, H = v['w'], v['h']
    defs += f'<radialGradient id="soft">{stops((0, "#0b2545", .5), (.5, "#0b2545", .3), (1, "#0b2545", 0))}</radialGradient>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="{v["r"]}"/></clipPath>{defs}</defs><g clip-path="url(#card)">{body}</g></svg>')

# ---- the hop, shared by both cards ----------------------------------------------------------------------------------------
# The shiba stays in the middle and the world passes by. Every HOP seconds it lands on the next spot.

HOP, FLY, SPOTS, GAP = 1.3, .5, 7, 150            # seconds from landing to landing, seconds in the air, spots in one loop, pixels between them
LOOP, PACE = HOP * SPOTS, GAP / HOP               # seconds in one loop, pixels a second
STAND, SWAY = HOP - FLY, PACE * (HOP - FLY) / 2   # how long it stands on a spot, and how far it drifts with it
SET = 30                                          # its paws are this far left of the point the pictures of it turn around
BODY, NECK, BAR, BOX, DOT, TUFT = (-120, -26, 240, 210), (-62, -14, 124, 122), (-72, -172, 144, 188), (-72, -90, 144, 106), (-8, -8, 16, 16), (-34, -8, 68, 30)   # as in hop.py and boxes.py
MOVES = [(0, 'land'), (.05, 'squash'), (.11, 'deep'), (.2, 'squash'), (.27, 'up'), (.37, 'stand'), (.6, 'crouch'), (.73, 'launch'), (.82, 'rise'), (.93, 'top'), (1.12, 'fall')]
NECKS = dict(land=(2.2, 85.4), squash=(4, 75.1), deep=(5.2, 66.8), up=(3.1, 92.4), stand=(3.7, 88.5), crouch=(5, 80.4), launch=(.3, 111.5), rise=(1.4, 122), top=(3.7, 109), fall=(2.6, 90.1))    # printed by hop.py
STILL = 3 * HOP - .85                             # the moment shown to people who turned animations off

OFF = ' opacity="0"'

def spring(p, c=1.7): p = min(max(p, 0), 1) - 1; return 1 + (c + 1) * p ** 3 + c * p ** 2
def keys(name, total, points, ease='linear'):
    return f'@keyframes {name}{{' + ''.join(f'{min(100, max(0, 100 * t / total)):.2f}%{{{css}}}' for t, css in points) + f'}}.{name}{{animation:{name} {total:g}s {ease} infinite}}'
def shift(x, y): return f'transform:translate({n(x)}px,{n(y)}px)'

class Trip:
    """Where everything is, at any time. The shiba lands on spot i at i * HOP seconds. x: where it stands in the picture, wide: how wide that is."""
    def __init__(self, x, wide): self.x, self.wide = x, wide; self.early = (wide + 84 - x - SWAY) / PACE      # a spot comes into view this long before the landing
    def delay(self, i): return -((self.early - i * HOP) % LOOP)
    def local(self, i, t=STILL): return (t - i * HOP + self.early) % LOOP        # how long ago spot i came into view
    def passing(self): return keys('pass', LOOP, [(0, shift(self.wide + 84, 0)), (LOOP, shift(self.wide + 84 - LOOP * PACE, 0))])
    def spot(self, i, inside): return f'<g class="pass" style="animation-delay:{self.delay(i):.3f}s" transform="translate({n(self.wide + 84 - self.local(i) * PACE)} 0)">{inside}</g>'

def dog(O, path, moods):
    """path(t) is the height of the floor under its paws. moods: (time, face) over the whole loop."""
    order = list(dict.fromkeys(m for _, m in MOVES)); faces = list(dict.fromkeys(f for _, f in moods))
    body, bs = reel([load(O, f'hop-{m}') for m in order], 'body', BODY, 5, 80); head, hs = reel([load(O, f'face-{f}') for f in faces], 'face', NECK, 6, 84)
    ts = sorted({round(i * HOP + d, 3) for i in range(SPOTS) for d in (*np.linspace(0, .58, 13), STAND, *(STAND + FLY * np.linspace(0, 1, 9)[1:-1]))} | {LOOP})
    def at(t):
        d = t % HOP if t < LOOP else 0; x = SWAY - PACE * d if d <= STAND else -SWAY + 2 * SWAY * (d - STAND) / FLY; return x, -path(t % LOOP)
    now = STILL % HOP; pose = [m for t, m in MOVES if t <= now][-1]; mood = [f for t, f in moods if t <= STILL][-1]
    css = (keys('dog', LOOP, [(t, shift(*at(t))) for t in ts]) + play('body', bs, [(t, order.index(m)) for t, m in MOVES], HOP) + play('face', hs, [(t, faces.index(f)) for t, f in moods], LOOP)
           + f'@keyframes neck{{' + ''.join(f'{100 * t / HOP:.2f}%{{{shift(NECKS[m][0], -NECKS[m][1])}}}' for t, m in MOVES) + f'}}.neck{{animation:neck {HOP}s step-end infinite}}'
           + keys('shade', HOP, [(0, 'opacity:.7'), (.06, 'opacity:1'), (STAND - .06, 'opacity:1'), (STAND + .06, 'opacity:0'), (HOP - .1, 'opacity:0'), (HOP, 'opacity:.7')]))
    first = lambda html, name, spots, i: html.replace(f'<g class="{name}">', f'<g class="{name}" transform="translate({n(spots[i][0])} {n(spots[i][1])})">')
    return (f'<g class="dog" transform="translate({n(at(STILL)[0])} {n(at(STILL)[1])})"><ellipse class="shade" cx="{2 - SET}" cy="-1" rx="58" ry="10" fill="url(#soft)"/>{first(body, "body", bs, order.index(pose))}'
            f'<g class="neck" transform="translate({n(NECKS[pose][0])} {n(-NECKS[pose][1])})">{first(head, "face", hs, faces.index(mood))}</g></g>'), css

def flight(start, end, top): return lambda s: start + (end - start) * s + 4 * top * s * (1 - s)

# ---- Seorak: how well did it do? Every run raises a bar, high up among the peaks it is named after. -------------------------

RUNS = [(80, 1), (102, 1), (122, 1), (64, 0), (86, 1), (106, 1), (128, 1)]     # how high each bar goes, and whether the run went well
PAD, UP = 12, .42                                                         # an empty spot is this high; a bar takes this long to rise

def stars(wide, low, keep, seed=12):
    """keep: the box around the name, where no stars belong."""
    rng = np.random.default_rng(seed); out = ''
    for i in range(int(wide * low / 1500)):
        r, late, x, y = rng.choice([1.3, 2, 3], p=[.55, .33, .12]), rng.uniform(0, 6), rng.uniform(4, wide - 6), rng.uniform(5, low)
        if not (keep[0] < x < keep[2] and keep[1] < y < keep[3]): out += f'<rect class="star" style="animation-delay:-{late:.1f}s" x="{x:.0f}" y="{y:.0f}" width="{r}" height="{r}"/>'
    return out
STAR = '.star{fill:#fff;opacity:.85;animation:star 6s ease-in-out infinite}@keyframes star{0%,60%,100%{opacity:.85}80%{opacity:.2}}'

def climb(O, v, card, night):
    W, H = v['w'], v['h']; phone = W < 600; feet = H - (52 if phone else 46); trip = Trip((352 if phone else 540) - SET, W); base = feet - 34
    slide = (GAP - trip.x + 510) % GAP                                       # moves the grass so its pines stand between the bars on a phone too
    im = load(O, 'peaks-tall' if phone else 'peaks'); high = im.height * W / im.width; mountain = image(im, 'peaks', 0, base - high, W, high, 82)
    bank = image(wrap(load(O, 'bank'), 6), 'bank', -3, base - 62, 1206, 74, 76); grass = image(wrap(load(O, 'meadow'), 6), 'meadow', -3, feet - 190, 1206, 252, 66)
    # the bars. They come up out of the grass, so the part below it is cut off.
    a, b, c = [(x * math.cos(SLANT) - y * math.sin(SLANT), -(x * math.sin(SLANT) + y * math.cos(SLANT)) * math.sin(PITCH)) for x, y in ((-52.7, 37.2), (-52.7, -37.2), (52.7, -37.2))]
    ground = f'<clipPath id="soil"><path d="M-90-300V{n(a[1])}L{n(a[0])} {n(a[1])} {n(b[0])} {n(b[1])} {n(c[0])} {n(c[1])}H90V-300z"/></clipPath>'
    level = lambda i, d: PAD if d < .08 else PAD + (RUNS[i][0] - PAD) * spring((d - .08) / UP)
    css, bars, ts = '', '', [trip.early + .08 + UP * p for p in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1)]; hit = trip.early + .03
    for i, (tall, good) in enumerate(RUNS):
        css += keys(f'b{i}', LOOP, [(0, f'opacity:0;{shift(0, -PAD)}'), (hit, f'opacity:0;{shift(0, -PAD)}'), (hit + .001, f'opacity:1;{shift(0, -PAD)}')] + [(t, f'opacity:1;{shift(0, -level(i, t - trip.early))}') for t in ts] + [(LOOP, f'opacity:1;{shift(0, -tall)}')])
        now = trip.local(i) - trip.early; up = now >= .03
        bars += trip.spot(i, f'<g transform="translate(0 {feet})"><ellipse cx="-14" cy="3" rx="72" ry="15" fill="#0d3b2c" fill-opacity=".22"/><g clip-path="url(#soil)"><use class="pad" style="animation-delay:{trip.delay(i):.3f}s" href="#pad" y="{-PAD}"{OFF if up else ""}/>'
                             f'<g class="b{i}" style="animation-delay:{trip.delay(i):.3f}s" transform="translate(0 {n(-level(i, now) if up else -PAD)})"{"" if up else OFF}><use href="#{"good" if good else "bad"}"/></g></g><use href="#tuft" transform="translate(-44 13)"/><use href="#tuft" transform="translate(40 12) scale(-.8 .8)"/></g>')
    css += keys('pad', LOOP, [(0, 'opacity:1'), (hit, 'opacity:1'), (hit + .001, 'opacity:0'), (LOOP, 'opacity:0')])
    def path(t):
        i, d = int(t // HOP) % SPOTS, t % HOP
        return level(i, d) if d <= STAND else flight(RUNS[i][0], PAD, 46 if RUNS[i][0] < 100 else 26)((d - STAND) / FLY)
    moods = []
    for i, (tall, good) in enumerate(RUNS): t = i * HOP; moods += [(t, 'open'), (t + .08, 'shut'), (t + .2, ('wow' if tall > 120 else 'happy') if good else 'open')] + ([] if good else [(t + .26, 'oops')]) + [(t + .78, 'air')]
    pup, more = dog(O, path, moods)
    if night: mx, my, k = v['moon']; mountain = f'<circle cx="{mx}" cy="{my}" r="{n(210 * k)}" fill="url(#halo)"/>' + image(load(O, 'moon'), 'moon', mx - 92 * k, my - 92 * k, 184 * k, 184 * k, 82) + mountain
    sky = [(0, '#0a1740'), (.45, '#1d4384'), (.8, '#5b8fc4')] if night else [(0, '#1769d3'), (.38, '#338ae6'), (.63, '#93cef8'), (.84, '#fdf0d9')]
    style = (trip.passing() + css + more + (STAR if night else '') + f'.bank{{animation:bank 110s linear infinite}}@keyframes bank{{to{{transform:translateX(-1200px)}}}}'
             + f'.grass{{animation:grass {1200 / PACE:.3f}s linear -{slide / PACE:.3f}s infinite}}@keyframes grass{{to{{transform:translateX(-1200px)}}}}')
    defs = (down('sky', *sky) + (f'<radialGradient id="halo">{stops((0, "#ffe9b5", .7), (.42, "#ffe2a6", .42), (.56, "#a9c4ff", .2), (1, "#7ea6ff", 0))}</radialGradient>' if night else '') + ground + f'<g id="bank">{bank}</g><g id="grass">{grass}</g>'
            + ''.join(f'<g id="{i}">{still(load(O, f), i, box, 82)}</g>' for i, f, box in (('good', 'bar-good', BAR), ('bad', 'bar-bad', BAR), ('pad', 'bar-pad', BAR), ('tuft', 'tuft', TUFT))))
    body = (f'<path fill="url(#sky)" d="M0 0H{W}V{base}H0z"/>' + (stars(W, base - 150, (v['sign'][0] - 14, v['sign'][1] - 66, v['sign'][0] + 214, v['sign'][1] + 42)) if night else '') + mountain + '<g class="bank"><use href="#bank"/><use href="#bank" x="1200"/></g>'
            + f'<g class="grass" transform="translate({n(-((PACE * STILL + slide) % 1200))} 0)"><use href="#grass"/><use href="#grass" x="1200"/></g>{bars}<g transform="translate({trip.x + SET} {feet})">{pup}</g>' + sign(O, v, card, '#0a1d44' if night else '#174a86'))
    return page(v, style, defs, body)

# ---- Salidium: what did it do, and why? Every step it takes stays there as a box, deep inside the mountain. ----------------

STEPS = [('prompt', 78), ('bone', 86), ('code', 80), ('look', 92), ('code', 82), ('prompt', 78), ('look', 87)]     # the picture on each box, and how high its top is above the water
def trail(O, v, card, night):
    W, H = v['w'], v['h']; phone = W < 600; water = H - (96 if phone else 66); line = water - (96 if phone else 70); trip = Trip((352 if phone else 540) - SET, W)
    css, spots = '', ''; seen = trip.early - .1; dots = [(j + 1) / 8 for j in range(7)]; hop_top = 22
    pop = [(0, 'opacity:0;transform:scale(.2)'), (seen, 'opacity:0;transform:scale(.2)'), (seen + .03, 'opacity:1;transform:scale(.55)')] + [(seen + .03 + .33 * p, f'opacity:1;transform:scale({.55 + .45 * spring(p, 2.6):.3f})') for p in (.2, .4, .6, .8, 1)] + [(LOOP, 'opacity:1;transform:none')]
    css += keys('pop', LOOP, pop)
    css += ''.join(keys(f'd{j}', LOOP, [(0, 'opacity:0;transform:scale(0)'), (trip.early + STAND + FLY * s, 'opacity:0;transform:scale(0)'), (trip.early + STAND + FLY * s + .09, 'opacity:1;transform:scale(1.5)'), (trip.early + STAND + FLY * s + .2, 'opacity:1;transform:none'), (LOOP, 'opacity:1;transform:none')]) for j, s in enumerate(dots))
    css += f'.rip{{fill:none;stroke:#fff;stroke-width:2;opacity:0}}' + keys('rip', LOOP, [(0, 'opacity:0;transform:scale(.4)'), (trip.early, 'opacity:0;transform:scale(.4)'), (trip.early + .06, 'opacity:.9;transform:scale(.6)'), (trip.early + 1.3, 'opacity:0;transform:scale(1.9)'), (LOOP, 'opacity:0;transform:scale(1.9)')])
    dip = lambda d: 0 if d > .58 else -9 * math.sin(math.pi * min(1, d / .22)) * (d < .22) + 3 * math.sin(math.pi * min(1, max(0, d - .22) / .3)) * (d >= .22)      # a box gives a little when it lands
    css += keys('dip', LOOP, [(0, shift(0, 0))] + [(trip.early + d, shift(0, -dip(d))) for d in np.linspace(0, .58, 13)] + [(LOOP, shift(0, 0))])
    for i, (icon, high) in enumerate(STEPS):
        lag = f'style="animation-delay:{trip.delay(i):.3f}s"'; now = trip.local(i) - trip.early; on = '' if now > -.05 else OFF; arc = flight(high, STEPS[(i + 1) % SPOTS][1], hop_top)
        steps = ''.join(f'<g transform="translate({n(GAP * s)} {n(-arc(s) - 7)})"><g class="d{j}" {lag}{"" if now > STAND + FLY * s else OFF}><use href="#dot"/></g></g>' for j, s in enumerate(dots))
        spots += trip.spot(i, f'<g transform="translate(0 {water})"><ellipse class="rip" {lag} rx="58" ry="10"/><g transform="translate(0 {high}) scale(1 -1)"><g class="dip" {lag}><g class="pop" {lag}{on}><use href="#{icon}-m"/></g></g></g>'
                              f'{steps}<g transform="translate(0 {-high})"><g class="dip" {lag}><g class="pop" {lag}{on}><use href="#{icon}"/></g></g></g></g>')
    def path(t):
        i, d = int(t // HOP) % SPOTS, t % HOP
        return STEPS[i][1] + dip(d) if d <= STAND else flight(STEPS[i][1], STEPS[(i + 1) % SPOTS][1], hop_top)((d - STAND) / FLY)
    moods = []
    for i, (icon, _) in enumerate(STEPS): t = i * HOP; moods += [(t, 'open'), (t + .08, 'shut'), (t + .2, 'wow' if icon == 'bone' else 'open'), (t + .78, 'air')]
    pup, more = dog(O, path, moods)
    im = load(O, 'cave-tall' if phone else 'cave'); high = im.height * W / im.width; far, deep = ('#1b5c8f', '#071a3c') if night else ('#8fdce0', '#1f7fa0')
    mid = line + .4 * (water - line); isle = image(load(O, 'isles'), 'isles', 0, -82, 1200, 96, 80); tips = json.loads((O / f'{"cave-tall" if phone else "cave"}.json').read_text())
    style = (trip.passing() + css + more + f'.isles{{animation:isles {1200 / PACE / .5:.2f}s linear infinite}}@keyframes isles{{to{{transform:translateX(-1200px)}}}}'
             + '.glint{fill:#fff;animation:glint 5.2s ease-in-out infinite}@keyframes glint{0%,14%,100%{transform:scale(0)}7%{transform:none}}')
    glints = ''.join(f'<g transform="translate({n(x)} {n(line - y)})"><path class="glint" style="animation-delay:-{(i * 2.1) % 5.2:.1f}s" d="M-1-10h2v7h2v2h7v2h-7v2h-2v7h-2v-7h-2v-2h-7v-2h7v-2h2z" transform="scale({[0, 1, 0, .7][i % 4]})"/></g>' for i, (x, y, _) in enumerate(tips))
    defs = (down('deep', (0, far, .25), (.35, deep, .5), (1, deep, .86)) + f'<g id="cave">{image(im, "cave", 0, line - high, W, high, 82)}</g><g id="isle">{isle}</g>'
            + ''.join(f'<g id="{i}{t}">{still(sunken(load(O, f"step-{i}{t}"), "#17406e" if night else "#4fb0c4") if t else load(O, f"step-{i}"), i + t, BOX, 82)}</g>' for i in sorted({s[0] for s in STEPS}) for t in ('', '-m')) + f'<g id="dot">{still(load(O, "dot"), "dot", DOT, 84)}</g>')
    body = (f'<use href="#cave"/><use href="#cave" transform="translate(0 {2 * line}) scale(1 -1)"/><path fill="url(#deep)" d="M0 {line}H{W}V{H}H0z"/>{glints}'
            f'<g transform="translate(0 {n(mid)})"><g class="isles"><g transform="scale(1 -1)" opacity=".5"><use href="#isle"/><use href="#isle" x="1200"/></g><use href="#isle"/><use href="#isle" x="1200"/></g></g>{spots}'
            f'<g transform="translate({trip.x + SET} {water})">{pup}</g>' + sign(O, v, card, '#0a1d44' if night else '#0f3f5c'))
    return page(v, style, defs, body)

SCENES = dict(climb=climb, trail=trail)

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'assets'; out.mkdir(exist_ok=True); sizes = dict(wide=('', WIDE), phone=('-phone', PHONE)); want = sys.argv[2:]
    for time in [t for t in ('day', 'night') if t in want or not set(want) & {'day', 'night'}]:
        for tag, v in [sizes[s] for s in ('wide', 'phone') if s in want or not set(want) & {'wide', 'phone'}]:
            for card in CARDS:
                svg = SCENES[card['scene']](HERE / 'out' / time, v, card, time == 'night'); (out / f'{card["file"]}-{time}{tag}.svg').write_text(svg); print(f'{card["file"]}-{time}{tag}.svg', round(len(svg) / 1024), 'KB')
