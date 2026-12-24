"""The shiba, in parts. To match a real dog, change COAT."""
import math
from vox import Blocks

COAT = dict(fur='#ec9440', dark='#df8330', cream='#fff4e2', brow='#ffd3a1', ear='#ffe3c0', toe='#c9a27c', ink='#2a1c1c', tongue='#f0776b', scarf='#1f4a86')
fur, dark, cream, brow, ear, toe, ink, tongue, scarf = (COAT[k] for k in 'fur dark cream brow ear toe ink tongue scarf'.split())

def ball(p, c, r, k):
    """Is p inside a box with rounded corners? k = 2 is a ball, 9 is a brick."""
    return sum(abs((v - a) / b) ** k for v, a, b in zip(p, c, r)) <= 1

EYES = {
    'open': [(5, 8), (6, 8), (7, 8), (5, 9), (6, 9), (7, 9), (5, 10), (6, 10), (7, 10)],
    'half': [(4, 9), (5, 9), (6, 9), (7, 9), (8, 9), (5, 8), (6, 8), (7, 8)],
    'shut': [(4, 9), (5, 8), (6, 8), (7, 8), (8, 9)],
    'happy': [(4, 8), (5, 9), (6, 10), (7, 9), (8, 8)],
}

def head(eyes='open', ears=0.0, flap=None, hang=False):
    """28 wide, 28 deep, 27 tall, looking toward -y. ears: how far they lie back. flap: 0 to 1, the tongue flies in the wind. hang: it just hangs out."""
    m, box = Blocks(), ((0, 28), (0, 34), (0, 27))
    off = lambda x: abs(x - 13.5)
    def shape(x, y, z, _):
        a, k = off(x), z - 18
        p = (a, y + 0.5, z + 0.5)
        if ball(p, (0, 17, 9.5), (12, 8.6, 9.2), 4.6) or ball(p, (8, 14.6, 5), (5.4, 6.6, 4.6), 4): return fur
        if ball(p, (0, 9, 4.4), (5.4, 7, 3.9), 4): return cream
        if 7 < z < 15 and 3 < a < 8.6 and 7 < y < 13: return fur
        if 0 <= k < 7 and a < 11.6 - k * 0.45 and a > 3.9 + k * 0.85 and 13 <= y - round(ears * k) <= 16.4 - k * 0.2: return fur
    def coat(x, y, z, now):
        if not now: return
        a, k = off(x), z - 18
        if k > 0: return (ear, fur) if k < 5 and a < 10.3 - k * 0.45 and a > 4.9 + k * 0.85 else fur
        if 13 <= z <= 14 and 4.6 < a < 7.6 and y < 13: return brow
        if y < 15 and z <= (5 if a < 2 else 6 if a < 4 else 7): return cream
        if z < 2 and y < 20: return cream
        if z > 16 or (y < 13 and a < (2 if z < 11 else 3 if z < 13 else 4 if z < 15 else 8)): return dark
    m.paint(box, shape).paint(box, coat)
    def dab(x, z, c):
        for y in range(28):
            was = m.get(x, y, z)
            if was: return m.set(x, y, z, (c, was if isinstance(was, str) else fur))
    for x in (12, 13, 14, 15):
        for z in (6, 7):
            for y in (1, 2, 3):
                if y > 1 or z == 7 or 12 < x < 15: m.set(x, y, z, ink)
    for a, z in ((0, 3), (1, 3), (2, 3), (3, 4)):
        for x in (13 - a, 14 + a): dab(x, z, ink)
    if flap is None and not hang:
        for x in (13, 14):
            for z in (1, 2): dab(x, z, tongue)
    else:
        for x in range(11, 17):
            for z in (1, 2):
                if z == 2 or 11 < x < 16: dab(x, z, '#7d2b35')
    if hang:
        for z in range(-3, 2):
            for x in range(12, 16):
                if z > -3 or 12 < x < 15:
                    for y in (1, 2): m.set(x, y, z, '#d95d55' if x in (13, 14) and z > -2 else tongue)
    elif flap is not None:
        for i in range(9):
            low = round(-0.12 * i + 1.5 * (i / 8) * math.sin(0.8 * i - 2 * math.pi * flap))
            for h in range(3 if i < 8 else 2): m.set(13 - i, 0, low + h, tongue)
    for right in (False, True):
        for a, z in EYES[eyes]: dab(14 + a if right else 13 - a, z, ink)
        if eyes == 'open': dab(19 if right else 6, 10, '#ffffff')
    return m

def tail():
    """20 wide, 9 deep, 24 tall. Comes up and curls over, cream along the inside. Attached at TAIL."""
    m = Blocks()
    spine = []
    for i in range(60):
        t = i / 59; a = -0.8 + t * 4.7; R = 5.6 - t * 2.4
        spine.append((10.4 + R * math.cos(a), 14 + R * math.sin(a), 3.5 + 1.1 * math.sin(t * 2.6) - t * 0.5, t))
    def shape(x, y, z, _):
        if math.hypot(x + 0.5 - 10.4, z + 0.5 - 14) < 3.6 and abs(y + 0.5 - 4.5) < 3: return cream
        best, on, inside = 9, 0, False
        for sx, sz, r, t in spine:
            q = math.hypot(x + 0.5 - sx, z + 0.5 - sz, (y + 0.5 - 4.5) * 0.86) / r
            if q < best: best, on, inside = q, t, math.hypot(x + 0.5 - 10.4, z + 0.5 - 14) < math.hypot(sx - 10.4, sz - 14) - 1.4
        if best <= 1: return cream if on > 0.72 or inside else fur
        if z < 11 and abs(x + 0.5 - 14.6) < 3.6 and abs(y + 0.5 - 4.5) < 3.4: return fur
    return m.paint(((0, 20), (0, 9), (0, 24)), shape)
TAIL = (15, 4.5, 1)

def body():
    """The body, with its scarf. The head sits on top of its front end, at y = 14."""
    m, box = Blocks(), ((-14, 14), (0, 40), (-20, 3))
    def shape(x, y, z, _):
        p = (abs(x + 0.5), y + 0.5, z + 0.5)
        if ball(p, (0, 21, -8), (10, 17, 8.4), 3.2) or ball(p, (0, 31, -8.5), (10.6, 7.5, 8.6), 3): return fur
        if ball(p, (0, 7.5, -4), (8.2, 7, 8), 3): return fur  # neck
    def coat(x, y, z, now):
        if not now: return
        if 5 <= y <= 8: return scarf
        if z < -12 or (y < 12 and z < -7): return cream
    return m.paint(box, shape).paint(box, coat)

def thigh():
    """Upper leg, hanging down from 0,0,0."""
    return Blocks().paint(((-5, 5), (-5, 5), (-10, 4)), lambda x, y, z, _: fur if ball((x + 0.5, y + 0.5, z + 0.5), (0, 0, -3), (4.2, 4.4, 6.4), 3.4) else None)

def shin():
    """Lower leg with a paw, hanging down from 0,0,0. Toes toward -y."""
    m = Blocks()
    def shape(x, y, z, _):
        p = (x + 0.5, y + 0.5, z + 0.5)
        if ball(p, (0, 0, -3.5), (3.5, 3.6, 6), 3.6): return fur if z > -4 else cream
        if ball(p, (0, -1.2, -8.4), (3.9, 5, 2.8), 3.4): return cream
    m.paint(((-5, 5), (-8, 6), (-13, 4)), shape)
    for x in (-2, 1):
        for z in (-9, -8):
            for y in range(-8, 0):
                if m.get(x, y, z): m.set(x, y, z, (toe, cream)); break
    return m
