"""Draws the README: my real GitHub year, a shiba that runs along it and changes its color, and hello in Korean and Chinese.

    GITHUB_TOKEN=... python3 draw.py out
"""
import bisect
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request

USER = 'glendonC'
SINCE = 2025                                                   # the headline counts from January 1 of this year, so it only grows
SITES = {'site': 'glendonchin.com', 'world': 'twinklingreality.com'}
SCHOOLS = [('University of Texas at Austin', 'MS Data Science'),
           ('University of Virginia', 'BA Computer Science'),
           ('Sogang University', 'Korean Language Education Center'),
           ('Yonsei University', 'Study Abroad')]

# four palettes, quiet day to busy day. On a dark page busy means bright.
COLORS = {
    'light': [['#DDF5A6', '#97E36D', '#35C968', '#0BA457'], ['#BDEFF5', '#72D3F7', '#2FA8FF', '#1668F2'],
              ['#FFEE9C', '#FFD544', '#FFAE17', '#F98200'], ['#FFD7BA', '#FFAC86', '#FF7759', '#EF3D36']],
    'dark': [['#0E6B3E', '#14A857', '#5BDC6F', '#D2F77F'], ['#1650B8', '#2489F5', '#5CC6FF', '#BDF3FA'],
             ['#B35A00', '#F28C0A', '#FFC02E', '#FFEE90'], ['#A82A2B', '#EE4B40', '#FF8E6C', '#FFD2B0']]}
EMPTY = {'light': '#EEF0F2', 'dark': '#1B212A'}
PAGE = {'light': '#fff', 'dark': '#0d1117'}
DARK = '#14171c'                                               # the shiba's eye and nose

# for the hellos every day splits into four, so the seven days of a week give fourteen rows to write in
HELLO = [
    ('..###....#.  #........#|.#...#...#.  #.....####|#.....#..#.  #........#|#.....#..##  #.....####|.#...#...#.  #........#|'
     '..###....#.  #######..#|.........#.  ..........|.#.......#.  ..#######.|.#.........  .#.......#|.#.........  .#.......#|'
     '.#########.  ..#######.'),
    ('..#.#.......  ..#..#####..|..#.#######.  ..#......#..|.#..#.....#.  ####....#...|.#.#...#..#.  .#.#...#....|##.....#....  .#.#...#....|'
     '.#...#.#.#..  .#.########.|.#...#.#.#..  #..#...#....|.#..#..#..#.  .#.#...#....|.#.#...#..#.  ..#....#....|.#.....#....  .#.#...#....|'
     '.#....##....  #....###....')]

LOOP = 20                                                      # seconds
RUNS = [18., 2.2, 7.7, 12.9]                                   # when the shiba sets off to bring palette 0, 1, 2, 3
FLIP = .42
LETTERS = json.loads((pathlib.Path(__file__).parent / 'letters.json').read_text())
OFF = '*{animation:none!important}'


# ---------- data

def ask(query, **variables):
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': query, 'variables': variables}).encode(),
                                 {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Content-Type': 'application/json', 'User-Agent': 'readme-year'})
    with urllib.request.urlopen(req, timeout=30) as r:
        answer = json.load(r)
    if answer.get('errors'):
        raise SystemExit('GitHub said: ' + '; '.join(e.get('message', '?') for e in answer['errors']))
    return answer['data']['user']['contributionsCollection']['contributionCalendar']


def fetch(today):
    """(days of the last year as (date, level 0-4), contributions since SINCE). Only counts, never a project name."""
    cal = ask('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays'
              '{date contributionCount}}}}}}', u=USER)
    days = [(dt.date.fromisoformat(d['date']), d['contributionCount']) for w in cal['weeks'] for d in w['contributionDays']]
    # GitHub's own shades go by size, so a few giant days turn all the others pale. Here each day is ranked against the rest.
    ranked = sorted(n for _, n in days if n)
    days = [(d, 1 + 4 * bisect.bisect_left(ranked, n) // len(ranked) if n else 0) for d, n in days]
    total = sum(ask('query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){contributionsCollection(from:$a,to:$b)'
                    '{contributionCalendar{totalContributions}}}}', u=USER, a=f'{y}-01-01T00:00:00Z', b=f'{y}-12-31T23:59:59Z')['totalContributions']
                for y in range(SINCE, today.year + 1))
    return days, total


# ---------- drawing

class Page:
    def __init__(self, theme, phone):
        self.theme, self.phone, self.colors = theme, phone, COLORS[theme]
        self.W, self.N, self.gap, self.round = (376, 18, 3.9, 3.4) if phone else (846, 29, 5.3, 4.5)
        self.small = 14.5 if phone else 17
        self.pitch = (self.W + self.gap) / self.N
        self.run = 1.35 if phone else 1.75                     # seconds from one side to the other

    def day(self, palette, level):
        return self.colors[palette][level - 1] if level else EMPTY[self.theme]

    def ink(self, palette):
        return self.colors[palette][3 if self.theme == 'light' else 2]

    def late(self, x):
        return f'style="--d:{x / self.W * self.run:.2f}s"'

    def text(self, words, x, y, size, weight='500', track=-.01, end=False, shift=0):
        k, at, out = size / 100, 0, []
        for c in words:
            width, d = LETTERS[weight][c]
            out.append((at, d))
            at += width * k + track * size
        at -= track * size
        if end:
            x -= at
        self.right = x + at
        return ''.join(f'<path class="t" {self.late(x + a + shift)} transform="translate({x + a:.1f} {y:.1f})scale({k:.3f})" fill="{self.ink(0)}" d="{d}"/>'
                       for a, d in out if d)

    def text_css(self, prop='fill', name='t'):
        steps = ''.join(f'{100 * RUNS[n] / LOOP:.3f}%{{{prop}:{self.ink(n - 1)}}}{100 * (RUNS[n] + .22) / LOOP:.3f}%{{{prop}:{self.ink(n)}}}' for n in (1, 2, 3, 0))
        return (f'.{name}{{animation:{name} {LOOP}s infinite both;animation-delay:calc(var(--d) - {LOOP}s)}}'
                f'@keyframes {name}{{0%,100%{{{prop}:{self.ink(0)}}}{steps}}}')


def svg(w, h, css, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:.0f}"><style>{css}@media(prefers-reduced-motion:reduce){{{OFF}}}</style>{body}</svg>'


def link(p, words, side):
    w, h, z = p.W // 2, 26 if p.phone else 34, p.small
    body, y = p.text(words, 0, h - 10, z, shift=side * w), h - 10 - z * .06
    a, x = z * .46, p.right + z * .34
    body += (f'<path class="k" {p.late(x + side * w)} d="M{x:.1f} {y:.1f}L{x + a:.1f} {y - a:.1f}M{x + a * .18:.1f} {y - a:.1f}H{x + a:.1f}V{y - a * .18:.1f}" '
             f'fill="none" stroke="{p.ink(0)}" stroke-width="{z * .09:.2f}"/>')
    return svg(w, h, p.text_css() + p.text_css('stroke', 'k'), body)


def shiba(p, n, floor, size):
    """One run, in the color it brings. Facing right, paws on 0."""
    ink, pale, far = p.ink(n), p.day(n, 1 if p.theme == 'light' else 4), p.day(n, 3 if p.theme == 'light' else 2)
    leg = lambda x, kind, c: (f'<g transform="translate({x} -17)"><path class="{kind}" d="M0 -5L{"1 5L-1 13.5H2.5" if kind[0] == "f" else "-2.5 4L1 9L-1 13.5H2.5"}" '
                              f'fill="none" stroke="{c}" stroke-width="8.4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    body = (leg(20, 'f b', far) + leg(-15, 'h b', far)
            + f'<g class="w"><path d="M-23 -34C-39 -36 -42 -56 -29 -60C-17 -63 -10 -51 -19 -46" fill="none" stroke="{ink}" stroke-width="12" stroke-linecap="round"/>'
            + f'<path d="M-29 -59.500C-19 -61 -14 -51 -19.500 -47" fill="none" stroke="{pale}" stroke-width="5.500" stroke-linecap="round"/></g>'
            + leg(-21, 'h', ink) + leg(14, 'f', ink)
            + f'<path d="M-30 -29C-31 -43 -17 -45 -3 -44C7 -44 12 -48 17 -55L46 -40C42 -34 36 -31 33 -25C29 -15 22 -12.500 12 -13C3 -13.500 -5 -16 -13 -14C-23 -11 -29 -17 -30 -29Z" fill="{ink}"/>'
            + f'<path d="M36 -32C35 -29 34 -27 33 -25C29 -15 22 -12.500 12 -13C7 -13.200 3 -14 -1 -14.500C12 -18 27 -22 36 -32Z" fill="{pale}"/>'
            + f'<path d="M20 -60L19.500 -75C19.500 -77.500 22 -78 23.500 -76.500L34 -66ZM36 -66L42.500 -77.500C43.500 -79 46 -78.500 46.200 -76.500L47.500 -61Z" fill="{ink}"/>'
            + f'<path d="M17 -52C17 -63 25 -69 35 -69C45 -69 51 -63 52 -56C56.500 -56 60 -54 60 -49.500C60 -45 56 -43 52 -42.500C48 -38 42 -36 35 -36C25 -36 17 -42 17 -52Z" fill="{ink}"/>'
            + f'<path d="M60 -49.500C60 -45 56 -43 52 -42.500C48 -38 42 -36 35 -36C30 -36 25.500 -37.500 22.500 -40C29 -40 33 -42 36 -46C39 -50 45 -51 50 -50C54 -49.500 57 -50 60 -49.500Z" fill="{pale}"/>'
            + f'<ellipse cx="57.500" cy="-52.800" rx="3" ry="2.400" fill="{DARK}"/><circle cx="44.500" cy="-55.500" r="2.600" fill="{DARK}"/>'
            + f'<ellipse cx="43" cy="-61.500" rx="3" ry="2" fill="{pale}"/>')
    if n == 0:                                                 # it carries today's square home
        body += f'<rect class="g" x="54" y="-50" width="17" height="17" rx="3.5" fill="{p.day(0, 3)}" stroke="{PAGE[p.theme]}" stroke-width="2.500"/>'
    return f'<g class="s s{n}"><g transform="translate(0 {floor:.1f})scale({size})"><g class="u">{body}</g></g></g>'


def shiba_css(p, size):
    lead, out = 30 * size, 90 * size
    span = p.run / p.W * (p.W + 2 * out)
    css = (f'.s{{visibility:hidden}}.u,.f,.h,.w{{animation:u .34s linear infinite}}.f,.h{{transform-origin:0 -5px}}.w{{transform-origin:-23px -34px}}.f{{animation-name:f}}.h{{animation-name:h}}'
           f'.w{{animation-name:w}}.b{{animation-delay:-.29s}}'
           '@keyframes u{0%,100%{transform:translateY(1px) rotate(4deg)}25%{transform:translateY(-4px)}50%{transform:translateY(1px) rotate(-4deg)}75%{transform:translateY(-5px)}}'
           '@keyframes f{0%,100%{transform:rotate(38deg)}50%{transform:rotate(-52deg)}}@keyframes h{0%,100%{transform:rotate(-34deg)}50%{transform:rotate(50deg)}}'
           '@keyframes w{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(8deg)}}')
    for n in range(4):
        a = RUNS[n] - (out - lead) / p.W * p.run
        b = min(a + span, LOOP - .02)
        css += (f'.s{n}{{animation:s{n} {LOOP}s linear infinite}}@keyframes s{n}{{0%,{100 * a / LOOP - .01:.3f}%{{visibility:hidden;transform:translateX({-out:.0f}px)}}'
                f'{100 * a / LOOP:.3f}%{{visibility:visible;transform:translateX({-out:.0f}px)}}{100 * b / LOOP:.3f}%{{visibility:visible;transform:translateX({p.W + out:.0f}px)}}'
                f'{100 * b / LOOP + .01:.3f}%,100%{{visibility:hidden;transform:translateX({p.W + out:.0f}px)}}}}')
    return css


def year(p, days, total):
    W, N, P, top = p.W, p.N, p.pitch, 240 if p.phone else 200
    side, H = P - p.gap, top + 7 * P - p.gap + (26 if p.phone else 32)
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]    # GitHub's year starts on a Sunday, today is last
    now, before = weeks[-N:], weeks[max(0, len(weeks) - 2 * N):][:N]

    # my days: palette 0 is the latest stretch, palette 1 the one before
    grid, kinds, last = '', set(), len(weeks[-1]) - 1
    for c in range(N):
        for r in range(7):
            a, b = (w[c][r][1] if r < len(w[c]) else 0 for w in (now, before))
            kinds.add((a, b))
            x = c * P + r * .8 * P
            if (c, r) == (N - 1, last):
                x += .3 / p.run * W                            # today lands after the shiba has passed
            grid += f'<rect class="c p{a}{b}" {p.late(x)} x="{c * P:.1f}" y="{top + r * P:.1f}" width="{side:.1f}" height="{side:.1f}" rx="{p.round}" fill="{p.day(0, a)}"/>'
    go, come = 'cubic-bezier(.7,0,1,.6)', 'cubic-bezier(.1,.7,.3,1.15)'
    at = lambda t, scale, ease='linear', fill='': f'{100 * t / LOOP:.3f}%{{{fill}transform:scale({scale});animation-timing-function:{ease}}}'
    css = f'.c{{transform-box:fill-box;transform-origin:center;animation:{LOOP}s infinite both;animation-delay:calc(var(--d) - {LOOP}s)}}'
    half = FLIP / 2
    for a, b in sorted(kinds):
        x, y = (f'fill:{p.day(n, l)};' for n, l in ((0, a), (1, b)))
        css += (f'.p{a}{b}{{animation-name:p{a}{b}}}@keyframes p{a}{b}{{' + at(0, 1, 'linear', x) + at(RUNS[1], 1, go, x) + at(RUNS[1] + half - .002, 0, 'step-end', x)
                + at(RUNS[1] + half, 0, come, y) + at(RUNS[1] + FLIP, 1, 'linear', y) + at(RUNS[2], 1, go, y) + at(RUNS[2] + half, 0, 'step-end', y)
                + at(RUNS[0] + half, 0, come, x) + at(RUNS[0] + FLIP, 1, 'linear', x) + at(LOOP, 1, 'linear', x) + '}')

    # the hellos
    q = P / 2
    s = q - p.gap * .55
    shift = (side - q - s) / 2
    square = f'h{s - 4:.1f}a2 2 0 0 1 2 2v{s - 4:.1f}a2 2 0 0 1-2 2h-{s - 4:.1f}a2 2 0 0 1-2-2v-{s - 4:.1f}a2 2 0 0 1 2-2z'
    for n, word in zip((2, 3), HELLO):
        rows = [''] + word.split('|')
        ink = [r for r in rows if r]
        left = min(len(r) - len(r.lstrip('. ')) for r in ink)
        width = max(len(r.rstrip('. ')) for r in ink) - left
        start = (2 * N - width) // 2 - left
        lit = {(start + i, j + (14 - len(rows)) // 2) for j, r in enumerate(rows) for i, c in enumerate(r) if c == '#'}
        quiet = p.day(n, 1) if p.theme == 'light' else EMPTY['dark']
        for c in range(N):
            for r in range(7):
                d = {True: '', False: ''}
                for i in (0, 1):
                    for j in (0, 1):
                        d[(2 * c + i, 2 * r + j) in lit] += f'M{c * P + shift + i * q + 2:.1f} {top + r * P + shift + j * q:.1f}{square}'
                grid += f'<g class="c h{n}" {p.late(c * P + r * .8 * P)}>' + ''.join(f'<path fill="{f}" d="{v}"/>' for f, v in ((quiet, d[False]), (p.day(n, 4), d[True])) if v) + '</g>'
        a, b = RUNS[n], RUNS[(n + 1) % 4]
        css += (f'.h{n}{{transform:scale(0);animation-name:h{n}}}@keyframes h{n}{{' + at(0, 0, 'step-end') + at(a + half, 0, come) + at(a + FLIP, 1) + at(b, 1, go) + at(b + half, 0, 'step-end') + at(LOOP, 0) + '}')

    # words
    number = f'{total:,}'
    if p.phone:
        size = min(92, 92 * 6 / len(number))
        words = p.text(f'contributions since {SINCE}', 0, 26, p.small) + p.text(number, -3, 104, size, '600', -.045)
        for i, (l, r) in enumerate(SCHOOLS):
            words += p.text(l, 0, 136 + i * 20.5, p.small) + p.text(r, W, 136 + i * 20.5, p.small, end=True)
    else:
        size = min(122, 122 * 6 / len(number))
        words = p.text(f'contributions since {SINCE}', 0, 30, p.small) + p.text(number, -5, 130, size, '600', -.045)
        for i, (l, r) in enumerate(SCHOOLS):
            words += p.text(l, W / 2, 49 + i * 27, p.small) + p.text(r, W - 1, 49 + i * 27, p.small, end=True)
    for n, stretch in enumerate((now, before)):
        names = [w[min(3, len(w) - 1)][0].strftime('%b') for w in stretch]
        starts = [c for c in range(N) if c == 0 or names[c] != names[c - 1]]
        words += f'<g class="m m{n}">' + ''.join(p.text(names[c], c * P, H - (5 if p.phone else 8), 13) for c, e in zip(starts, starts[1:] + [N]) if e - c >= 2) + '</g>'
        on = lambda k: 'visible' if k == n else 'hidden'
        css += (f'.m{n}{{visibility:{on(0)};animation:m{n} {LOOP}s step-end infinite}}@keyframes m{n}{{0%{{visibility:{on(0)}}}'
                + ''.join(f'{100 * (RUNS[k] + p.run / 2) / LOOP:.3f}%{{visibility:{on(k)}}}' for k in (1, 2, 3, 0)) + '}')
    dog = .48 if p.phone else .62
    return svg(W, H, css + p.text_css() + shiba_css(p, dog), grid + words + ''.join(shiba(p, n, top - 1, dog) for n in range(4)))


def everything(days, total):
    out = {}
    for theme in COLORS:
        for phone in (False, True):
            p = Page(theme, phone)
            made = {name: link(p, words, i) for i, (name, words) in enumerate(SITES.items())}
            made['year'] = year(p, days, total)
            for name, picture in made.items():
                end = f'{theme}{"-phone" if phone else ""}'
                out[f'{name}-{end}.svg'] = picture
                out[f'{name}-{end}-still.svg'] = picture.replace(f'@media(prefers-reduced-motion:reduce){{{OFF}}}', OFF)
    return out


if __name__ == '__main__':
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    days, total = fetch(dt.datetime.now(dt.timezone.utc).date())
    for name, picture in everything(days, total).items():
        (folder / name).write_text(picture)
    print(f'{total:,} contributions since {SINCE}, {sum(l > 0 for _, l in days)} of the last {len(days)} days')
