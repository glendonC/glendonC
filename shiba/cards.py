"""Builds one animated card for each project. The shiba is in all of them, doing something different in each.

To add a project: add a line to CARDS, run make.sh, and add its paragraph to the README. A scene of its own is one more function
like climb or trail, listed in SCENES. Everything moves with CSS, because a README can't run code.
Usage: cards.py [folder] [day] [night]"""
import sys, io, math, base64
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

WIDE = dict(w=846, h=400, r=16, sign=(44, 92), size=20.5)          # a computer
PHONE = dict(w=470, h=500, r=23, sign=(30, 96), size=22)           # a phone, where this is shrunk to about 324 pixels

SLANT, PITCH = math.radians(24), math.radians(10)
PLANE = f'{math.cos(SLANT):.4f} {-math.sin(SLANT) * math.sin(PITCH):.4f} 0 {math.cos(PITCH):.4f}'  # the name stands on this plane, and so do the words under it

def n(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

# ---- pictures ------------------------------------------------------------------------------------------------------------

def data(im, quality):
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=quality, alpha_quality=88, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

def load(O, name, k=1):
    im = Image.open(O / f'{name}.png').convert('RGBA')
    if O.name == 'night' and name[:4] in ('hop-', 'face'): im = ImageEnhance.Brightness(im).enhance(1.22)      # the dog should stand out at night
    return im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

def wrap(im, px):
    """Adds a bit of the other end to both ends, so two copies side by side show no seam."""
    a = np.asarray(im); return Image.fromarray(np.concatenate([a[:, -px:], a, a[:, :px]], 1))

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

CLOUDS = [(1, 430, 0, .75), (3, 40, 62, .8), (0, 640, 22, .8), (2, 930, -8, .9)]   # picture, x, y, size
def cloud_images(O): return ''.join(f'<g id="c{i}">{image(im, f"cloud{i}", 0, 0, im.width / 2, im.height / 2, 70)}</g>' for i in range(4) for im in [load(O, f'cloud{i}')])
def cloud_row(y): return '<g class="air">' + ''.join(f'<use href="#c{i}" transform="translate({x + far} {y + dy}) scale({k})"/>' for far in (0, 1200) for i, x, dy, k in CLOUDS) + '</g>'
AIR = '.air{animation:air 260s linear infinite}@keyframes air{to{transform:translateX(-1200px)}}'

def stars(v, bottom, seed=12):
    rng = np.random.default_rng(seed); out = ''
    for i in range(int(v['w'] * bottom / 1500)):
        r = rng.choice([1.3, 2, 3], p=[.55, .33, .12]); out += f'<rect class="star" style="animation-delay:-{rng.uniform(0, 6):.1f}s" x="{rng.uniform(4, v["w"] - 6):.0f}" y="{rng.uniform(5, bottom):.0f}" width="{r}" height="{r}"/>'
    return out
STAR = '.star{fill:#fff;opacity:.85;animation:star 6s ease-in-out infinite}@keyframes star{0%,60%,100%{opacity:.85}80%{opacity:.2}}'
HALO = f'<radialGradient id="halo">{stops((0, "#e6f0ff", .55), (.35, "#bcd4ff", .22), (1, "#bcd4ff", 0))}</radialGradient>'
def moon(O, x, y): return f'<circle cx="{x}" cy="{y}" r="120" fill="url(#halo)"/>' + image(load(O, 'moon'), 'moon', x - 38, y - 38, 76, 76, 84)

def page(v, style, defs, body):
    W, H = v['w'], v['h']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="card"><rect width="{W}" height="{H}" rx="{v["r"]}"/></clipPath>{defs}</defs><g clip-path="url(#card)">{body}</g></svg>')

# ---- the hop, shared by both cards ----------------------------------------------------------------------------------------
# The shiba stays in the middle and the world passes by. Every HOP seconds it lands on the next spot.

HOP, FLY, SPOTS, GAP = 1.3, .5, 7, 150            # seconds from landing to landing, seconds in the air, spots in one loop, pixels between them
LOOP, PACE = HOP * SPOTS, GAP / HOP               # seconds in one loop, pixels a second
STAND, SWAY = HOP - FLY, PACE * (HOP - FLY) / 2   # how long it stands on a spot, and how far it drifts with it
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
    return (f'<g class="dog" transform="translate({n(at(STILL)[0])} {n(at(STILL)[1])})"><ellipse class="shade" cx="-8" cy="1" rx="42" ry="5.5" fill="#0b2545" fill-opacity=".3"/>{first(body, "body", bs, order.index(pose))}'
            f'<g class="neck" transform="translate({n(NECKS[pose][0])} {n(-NECKS[pose][1])})">{first(head, "face", hs, faces.index(mood))}</g></g>'), css

def flight(start, end, top): return lambda s: start + (end - start) * s + 4 * top * s * (1 - s)

# ---- Seorak: how well did it do? Every run raises a bar. ------------------------------------------------------------------

RUNS = [(80, 1), (102, 1), (122, 1), (64, 0), (86, 1), (106, 1), (128, 1)]     # how high each bar goes, and whether the run went well
PAD, UP = 12, .42                                                         # an empty spot is this high; a bar takes this long to rise
PINE = (-52, -14, 104, 104)
TREES = [(60, 0, 36, 1), (250, 1, 31, 1.1), (330, 2, 38, .95), (720, 1, 37, .9), (905, 0, 30, 1.2), (1240, 2, 35, 1.05), (1330, 1, 31, 1.1), (1690, 0, 38, .9), (1900, 2, 30, 1.2), (2230, 1, 36, 1), (2420, 0, 33, 1.1)]

def climb(O, v, card, night):
    W, H = v['w'], v['h']; phone = W < 600; feet = H - (52 if phone else 46); shore = feet - 74; k = .72; long, belt = 1200 * k, 2700; trip = Trip(352 if phone else 540, W)
    land = image(wrap(load(O, 'land', .85), 6), 'land', -6 / 1.7 * k, shore - 200 * k, long + 12 / 1.7 * k, 320 * k, 76); grass = image(wrap(load(O, 'meadow'), 6), 'meadow', -3, feet - 108, 1206, 170, 66)
    pines = ''.join(f'<g id="p{i}">{still(load(O, f"pine-{i}"), f"pine{i}", PINE, 72)}</g>' for i in range(3)); trees = ''.join(f'<use href="#p{i}" transform="translate({a} {feet - b}) scale({s})"/>' for a, i, b, s in TREES)
    # the bars. They come up out of the grass, so the part below it is cut off.
    a, b, c = [(x * math.cos(SLANT) - y * math.sin(SLANT), -(x * math.sin(SLANT) + y * math.cos(SLANT)) * math.sin(PITCH)) for x, y in ((-52.7, 37.2), (-52.7, -37.2), (52.7, -37.2))]
    ground = f'<clipPath id="soil"><path d="M-90-300V{n(a[1])}L{n(a[0])} {n(a[1])} {n(b[0])} {n(b[1])} {n(c[0])} {n(c[1])}H90V-300z"/></clipPath>'
    level = lambda i, d: PAD if d < .08 else PAD + (RUNS[i][0] - PAD) * spring((d - .08) / UP)
    css, bars, ts = '', '', [trip.early + .08 + UP * p for p in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1)]; hit = trip.early + .03
    for i, (tall, good) in enumerate(RUNS):
        css += keys(f'b{i}', LOOP, [(0, f'opacity:0;{shift(0, -PAD)}'), (hit, f'opacity:0;{shift(0, -PAD)}'), (hit + .001, f'opacity:1;{shift(0, -PAD)}')] + [(t, f'opacity:1;{shift(0, -level(i, t - trip.early))}') for t in ts] + [(LOOP, f'opacity:1;{shift(0, -tall)}')])
        now = trip.local(i) - trip.early; up = now >= .03
        bars += trip.spot(i, f'<g transform="translate(0 {feet})"><ellipse cx="-22" cy="3" rx="82" ry="15" fill="#0d3b2c" fill-opacity=".22"/><g clip-path="url(#soil)"><use class="pad" style="animation-delay:{trip.delay(i):.3f}s" href="#pad" y="{-PAD}"{OFF if up else ""}/>'
                             f'<g class="b{i}" style="animation-delay:{trip.delay(i):.3f}s" transform="translate(0 {n(-level(i, now) if up else -PAD)})"{"" if up else OFF}><use href="#{"good" if good else "bad"}"/></g></g><use href="#tuft" transform="translate(-44 13)"/><use href="#tuft" transform="translate(40 12) scale(-.8 .8)"/></g>')
    css += keys('pad', LOOP, [(0, 'opacity:1'), (hit, 'opacity:1'), (hit + .001, 'opacity:0'), (LOOP, 'opacity:0')])
    def path(t):
        i, d = int(t // HOP) % SPOTS, t % HOP
        return level(i, d) if d <= STAND else flight(RUNS[i][0], PAD, 46 if RUNS[i][0] < 100 else 26)((d - STAND) / FLY)
    moods = []
    for i, (tall, good) in enumerate(RUNS): t = i * HOP; moods += [(t, 'open'), (t + .08, 'shut'), (t + .2, ('wow' if tall > 120 else 'happy') if good else 'open')] + ([] if good else [(t + .26, 'oops')]) + [(t + .78, 'air')]
    pup, more = dog(O, path, moods)
    sky = [(0, '#0b1a45'), (.35, '#1d3f7f'), (.6, '#3f78a8')] if night else [(0, '#2f8be6'), (.35, '#7cc6f8'), (.6, '#d9f1ff')]
    style = (AIR + trip.passing() + css + more + (STAR if night else '') + f'.land{{animation:land 90s linear infinite}}@keyframes land{{to{{transform:translateX(-{n(long)}px)}}}}'
             + f'.grass{{animation:grass {1200 / PACE:.3f}s linear infinite}}@keyframes grass{{to{{transform:translateX(-1200px)}}}}.trees{{animation:trees {belt / PACE:.3f}s linear infinite}}@keyframes trees{{to{{transform:translateX(-{belt}px)}}}}')
    defs = (down('sky', *sky) + cloud_images(O) + ground + f'<g id="land">{land}</g><g id="grass">{grass}</g>{pines}<g id="trees">{trees}</g>' + (HALO if night else '')
            + ''.join(f'<g id="{i}">{still(load(O, f), i, box, 82)}</g>' for i, f, box in (('good', 'bar-good', BAR), ('bad', 'bar-bad', BAR), ('pad', 'bar-pad', BAR), ('tuft', 'tuft', TUFT))))
    body = (f'<path fill="url(#sky)" d="M0 0H{W}V{H}H0z"/>' + (stars(v, shore - 130) + moon(O, W - 118, 74) if night else '') + cloud_row(shore - 222)
            + f'<g class="land"><use href="#land"/><use href="#land" x="{n(long)}"/></g><g class="grass"><use href="#grass"/><use href="#grass" x="1200"/></g>'
            + f'<g class="trees"><use href="#trees"/><use href="#trees" x="{belt}"/></g>{bars}<g transform="translate({trip.x} {feet})">{pup}</g>' + sign(O, v, card, '#0a1d44' if night else '#174a86'))
    return page(v, style, defs, body)

# ---- Salidium: what did it do, and why? Every step it takes stays there as a box. ------------------------------------------

STEPS = [('prompt', 78), ('look', 86), ('code', 80), ('bone', 92), ('code', 82), ('prompt', 78), ('look', 87)]     # the picture on each box, and how high its top is above the water
GEM = (-80, -16, 160, 176)
GEMS = [(110, 0, -14, .8), (560, 1, -20, .9), (820, 2, -12, 1), (1130, 1, -18, .75), (1420, 0, -16, .65)]               # where, which, how far below the horizon, size

def trail(O, v, card, night):
    W, H = v['w'], v['h']; phone = W < 600; water = H - (96 if phone else 66); line = water - (112 if phone else 114); trip = Trip(352 if phone else 540, W); belt = 1700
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
        spots += trip.spot(i, f'<g transform="translate(0 {water})"><ellipse class="rip" {lag} rx="58" ry="10"/><g transform="translate(0 {high}) scale(1 -1)" opacity=".6"><g class="dip" {lag}><g class="pop" {lag}{on}><use href="#{icon}-m"/></g></g></g>'
                              f'{steps}<g transform="translate(0 {-high})"><g class="dip" {lag}><g class="pop" {lag}{on}><use href="#{icon}"/></g></g></g></g>')
    def path(t):
        i, d = int(t // HOP) % SPOTS, t % HOP
        return STEPS[i][1] + dip(d) if d <= STAND else flight(STEPS[i][1], STEPS[(i + 1) % SPOTS][1], hop_top)((d - STAND) / FLY)
    moods = []
    for i, (icon, _) in enumerate(STEPS): t = i * HOP; moods += [(t, 'open'), (t + .08, 'shut'), (t + .2, 'wow' if icon == 'bone' else 'open'), (t + .78, 'air')]
    pup, more = dog(O, path, moods)
    sky = [(0, '#0a1740'), (.5, '#1d3f80'), (.82, '#4a83b3'), (1, '#8fc3d6')] if night else [(0, '#2f7fdc'), (.5, '#66b1ef'), (.74, '#b5dcf3'), (.9, '#ffe9c0'), (1, '#ffd595')]
    deep, haze = ('#0a2a5c', '#bfe9f2') if night else ('#2f7fc0', '#fff3d6')
    style = AIR + trip.passing() + css + more + (STAR if night else '') + f'.gems{{animation:gems {belt / PACE / .45:.2f}s linear infinite}}@keyframes gems{{to{{transform:translateX(-{belt}px)}}}}'
    crystals = '<g class="gems">' + ''.join(f'<g transform="translate({a + far} {line - b}) scale({s})"><use href="#g{i}-m" transform="scale(1 -1)" opacity=".6"/><use href="#g{i}"/></g>' for far in (0, belt) for a, i, b, s in GEMS) + '</g>'
    defs = (down('sky', *sky) + down('deep', (0, deep, 0), (1, deep, .6)) + down('haze', (0, haze, 0), (.5, haze, .85), (1, haze, 0)) + cloud_images(O) + (HALO if night else '')
            + ''.join(f'<g id="g{i}{t}">{still(load(O, f"gem-{i}{t}"), f"gem{i}{t}", GEM, 74)}</g>' for i in range(3) for t in ('', '-m'))
            + ''.join(f'<g id="{i}{t}">{still(load(O, f"step-{i}{t}"), i + t, BOX, 82)}</g>' for i in sorted({s[0] for s in STEPS}) for t in ('', '-m')) + f'<g id="dot">{still(load(O, "dot"), "dot", DOT, 84)}</g>')
    over = f'<path fill="url(#sky)" d="M0 0H{W}V{line}H0z"/>' + (stars(v, line - 24) if night else '')
    if night: defs += f'<g id="moon">{moon(O, W - 90 if phone else 740, 74)}</g>'; over += '<use href="#moon"/>'
    over += cloud_row(line - 118)
    body = (f'{over}<g transform="translate(0 {2 * line}) scale(1 -1)">{over}</g><path fill="url(#deep)" d="M0 {line}H{W}V{H}H0z"/><path fill="url(#haze)" d="M0 {line - 26}H{W}v52H0z"/>{crystals}{spots}'
            f'<g transform="translate({trip.x} {water})">{pup}</g>' + sign(O, v, card, '#0a1d44' if night else '#174a86'))
    return page(v, style, defs, body)

SCENES = dict(climb=climb, trail=trail)

if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'assets'; out.mkdir(exist_ok=True)
    for time in sys.argv[2:] or ['day', 'night']:
        for tag, v in (('', WIDE), ('-phone', PHONE)):
            for card in CARDS:
                svg = SCENES[card['scene']](HERE / 'out' / time, v, card, time == 'night'); (out / f'{card["file"]}-{time}{tag}.svg').write_text(svg); print(f'{card["file"]}-{time}{tag}.svg', round(len(svg) / 1024), 'KB')
