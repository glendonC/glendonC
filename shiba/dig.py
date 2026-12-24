"""Salidium: a dig, deep inside the mountain. A giant T-rex skull is stuck in the rock. Every landing of the shiba knocks off more of
the rock, so the wall is rendered once untouched, and once more for every stage of the dig.
Usage: dig.py folder scale samples [wide|tall] [stage...]   Stages: 0 untouched, 1 to 5 the pieces, 6 free but without its lower jaw,
7 only the lower jaw, 8 only the rest of the skull, 9 only the sand and the shovel, which are in front of all of it. Next to the pictures it writes a .json that says where things are."""
import json
from ground import *
from rex import model, JOINT

# size of the picture; the skull: where the tip of its snout is, how high its chin is, how big it is (pixels for 1/100 of its length), and which way it looks;
# the lantern: where it hangs; quiet: left of this the rock is plain, because the words are in front of it
VIEWS = {'wide': dict(size=(846, 264), skull=(612, 30, 2.3, 'left'), lantern=(636, 234), shovel=368, quiet=280),
         'tall': dict(size=(470, 346), skull=(300, 8, 1.98, 'left'), lantern=(326, 274), shovel=62, quiet=270)}
CELL, TURN, WALL, DEEP = 1.45, 24, 6, -20      # size of a block of the skull, its turn, where the wall is, and how far back the back of its head is
T, P = math.radians(TURN), math.radians(PITCH)

# the rock lies in layers: (up to this high, two shades)
LAYERS = ([(34, '#1a6b6a', '#13585a'), (41, '#56b3a2', '#469c8f'), (128, '#125052', '#0d4246'), (134, '#3f9689', '#33837a'), (196, '#165c5c', '#104c4f'), (202, '#358a80', '#2b776f'), (999, '#114a4e', '#0c3c42')] if NIGHT else
          [(34, '#179b91', '#108781'), (41, '#7ec6ab', '#65b79e'), (128, '#0e8081', '#097073'), (134, '#6dbda4', '#54ad97'), (196, '#139a95', '#0d8a88'), (202, '#5cb6a1', '#46aa99'), (999, '#0d8282', '#087173')])

class Skull:
    """All blocks of the skull, where they are in the world and on the screen, and in which stage of the dig they come out."""
    def __init__(self, view):
        tip, chin, s, way = view['skull']; self.s, self.way, self.v = s, 1 if way == 'left' else -1, CELL * s; self.tip, self.chin = tip, chin; head, low, (self.x0, self.z0) = model(CELL); self.parts = dict(head=head, jaw=low)
        self.front = DEEP - 100 * s * math.sin(T); keys_ = np.array(list(head) + list(low)); below = np.arange(len(keys_)) >= len(head); u, z = self.x0 + (keys_[:, 0] + .5) * CELL, self.z0 + (keys_[:, 2] + .5) * CELL
        self.x, self.y, self.z = self.world(u, keys_[:, 1] * CELL, z); self.up = self.z * math.cos(P) + self.y * math.sin(P)
        _, first = np.unique(np.stack([below * 1, keys_[:, 0], keys_[:, 2], keys_[:, 1]]), axis=1, return_index=True); order = np.stack([below * 1, keys_[:, 0], keys_[:, 2]])[:, first]; self.skin = first[np.r_[True, np.any(order[:, 1:] != order[:, :-1], axis=0)]]          # the blocks right at the front
        self.piece = np.where(below, np.where(u < 27, 1, np.where(u < 41, 2, np.where(u < 57, 3, np.where(u < 76, 4, 5)))), np.where(u < 25, 1, np.where(u < 40, 2, np.where(u < 55, 3, np.where(u < 74, 4, 5)))))
    def world(self, u, d, z): s = self.s; return self.tip + self.way * (u * s * math.cos(T) - d * s * math.sin(T)), self.front + u * s * math.sin(T) + d * s * math.cos(T), self.chin + z * s
    def screen(self, u, d, z): x, y, z = self.world(u, d, z); return x, z * math.cos(P) + y * math.sin(P)
    def middle(self, x): return self.front + np.clip(self.way * (x - self.tip), -20, 100 * self.s) * math.tan(T)       # how far back the middle of the skull is at x

    def build(self):
        tones = dict(zip((1, 2, 3, 4, 5), ((('#ffe6c8', '#ecc292'), ('#fff8ec', '#f3dcbc'), ('#fbdab2', '#e0b684'), ('#fff0dc', '#ecd0a8'), ('#0a2f3a', '#0a2f3a')) if not NIGHT else (('#ffdfb8', '#dcb27e'), ('#fff0dc', '#e8c9a0'), ('#f3cf9e', '#cfa26c'), ('#ffe8cc', '#dfbb8e'), ('#07211f', '#07211f')))))
        worn = ('#f0cc9c', '#d3ab7a') if not NIGHT else ('#e6bd88', '#c39661'); rng = np.random.default_rng(4); out = {}
        for name, cells_ in self.parts.items():
            b = Blocks(); old = {}
            for (i, j, k), what in cells_.items():
                if what in (1, 3) and (i, k) not in old: old[i, k] = rng.random() < .05 or noise(np.array(i * 9.), np.array(k * 9.), 60, 77) > .74
                b.set(i if self.way > 0 else -i - 1, j, k, worn if what in (1, 3) and old[i, k] else tones[what])
            o = solid(name, b, paint_material(name, .75, .25, emit=.05), (-self.x0 / CELL * self.way, .5, -self.z0 / CELL), self.v, grain=.03); o.rotation_euler[2] = T * self.way; o.location = (self.tip, self.front, self.chin); out[name] = o
        return out

def near(px, py, xs, ys, reach):
    """Is each point (px, py) within reach of any of the points (xs, ys)?"""
    g = 2.0; ox, oy = min(xs.min(), px.min()) - reach - 9, min(ys.min(), py.min()) - reach - 9; w, h = int((max(xs.max(), px.max()) + reach + 9 - ox) / g) + 1, int((max(ys.max(), py.max()) + reach + 9 - oy) / g) + 1
    m = np.zeros((w, h), bool); m[((xs - ox) / g).astype(int), ((ys - oy) / g).astype(int)] = True; out = m.copy(); r = int(reach / g)
    for a in range(-r, r + 1):
        c = int(math.sqrt(r * r - a * a)); line = np.zeros_like(m); acc = np.cumsum(np.pad(m, ((0, 0), (c + 1, c))), 1); line = (acc[:, 2 * c + 1:] - acc[:, :-2 * c - 1]) > 0; out |= np.roll(line, a, 0)
    return out[((px - ox) / g).astype(int), ((py - oy) / g).astype(int)]

class Rock:
    """The wall, in big cubes and small ones. In front of the skull it bulges out and hides it."""
    def __init__(self, view, skull):
        self.view, (wide, high) = view, view['size']; v = self.v = 4.4; self.i0, self.j0, self.X, self.Y = lattice(-90, wide + 90, -230, 70, v); self.k0 = -12; self.n = int((high + 90) / v) - self.k0; q = v / math.sqrt(2); X, Y = self.X, self.Y
        gx, gz = np.meshgrid(np.arange(-96, wide + 97, 6.), np.arange(-80, high + 101, 6.), indexing='ij'); cover = np.full(gx.shape, 999.); pick = np.random.default_rng(1).permutation(len(skull.x))[:2600]
        for x, y, z in zip(skull.x[pick], skull.y[pick], skull.z[pick]): cover = np.minimum(cover, y - 34 + 1.5 * np.maximum(0, np.hypot(gx - x, gz - z) - 18))
        def lump(m, seed):                              # one size of cubes: is each one solid at every stage, which shade does it have, and how deep in the rock is it
            I, J, K = (np.arange(c) + o for c, o in ((X.shape[0], self.i0), (X.shape[1], self.j0), (self.n, self.k0))); ci, cj, ck = I // m, J // m, K // m; ui, uj, uk = (np.arange(c.min(), c.max() + 1) for c in (ci, cj, ck)); rng = np.random.default_rng(seed); shape = (len(ui), len(uj), len(uk))
            x = np.broadcast_to(((ui[:, None] - uj[None, :]) * m * q)[..., None], shape); y = np.broadcast_to(((ui[:, None] + uj[None, :] + 1) * m * q)[..., None], shape); z = np.broadcast_to(((uk + .5) * m * v)[None, None, :], shape); shade = rng.random(shape)
            plane = WALL + 64 * (noise(x, z, 130, 41, 110) - .5) + 22 * (rng.random(shape) - .5) - 40 * np.clip((30 - z) / 30, 0, 1) - 60 * np.clip((z - high + 40) / 60, 0, 1); calm = np.clip((view['quiet'] - x) / 40, 0, 1) * np.clip((z - 60) / 20, 0, 1); plane = plane * (1 - calm) + (WALL + 24 * (rng.random(shape) - .5)) * calm
            bulge = cover[((x + 96) / 6).astype(int).clip(0, gx.shape[0] - 1), ((z + 80) / 6).astype(int).clip(0, gx.shape[1] - 1)] + 10 * (rng.random(shape) - .5); wall = np.minimum(plane, bulge); half = m * v / 2
            up = z * math.cos(P) + y * math.sin(P); reach = half * 1.18 + 3; ahead = y < skull.middle(x) + 12; stage = np.full(shape, 9)
            own = 34 * (rng.random(shape) - .5)                                                     # the edge of the hole is rough: some cubes hold on a little longer than their neighbors
            for s in range(5, 0, -1): mine = skull.piece == s; loose = own + 40 * (noise(z + 97 * s, x * 0, 40, 71) - .5); hit = near((x - loose * skull.way).ravel(), up.ravel(), skull.x[mine], skull.up[mine], reach).reshape(shape); stage[hit & ahead] = s           # the stage in which this cube falls off
            stage[(stage > 5) & ahead & near(x.ravel(), up.ravel(), skull.x, skull.up, reach).reshape(shape)] = 5
            pick_ = np.ix_(ci - ui[0], cj - uj[0], ck - uk[0]); return (y > wall)[pick_], shade[pick_], stage[pick_], (y - wall)[pick_], stage, pick_
        big, small = lump(6, 3), lump(3, 4); split = (np.random.default_rng(5).random(big[4].shape) < np.where(big[4] < 9, .85, .5))[big[5]]          # rubble around the skull, bigger rocks elsewhere
        self.occ, self.tone, self.stage, self.deep = (np.where(split, s, b) for s, b in zip(small[:4], big[:4])); self.occ &= ((X > -70) & (X < wide + 70))[..., None]; self.settle(skull)
    def settle(self, skull):
        """No cube hangs in the air: the ones that nothing holds any more fall down as well. So do cubes with a face that runs along the bone, where the two would show in stripes."""
        maps = [(np.arange(c) + o) // 3 for c, o in zip(self.occ.shape, (self.i0, self.j0, self.k0))]; maps = [m - m[0] for m in maps]; first = [np.searchsorted(m, np.arange(m[-1] + 1)) for m in maps]; occ, stage = self.occ[np.ix_(*first)], self.stage[np.ix_(*first)].copy(); back = self.Y[np.ix_(*first[:2])][..., None] > 52
        a, b, c = [w / (3 * self.v) for w in ((skull.x + skull.y)[skull.skin] / math.sqrt(2), (skull.y - skull.x)[skull.skin] / math.sqrt(2), skull.z[skull.skin])]; side = np.round(b); along = np.abs(b - side) * 3 * self.v < 4
        spot = [w[along].astype(int) - o // 3 for w, o in ((np.floor(a), self.i0), (side, self.j0), (np.floor(c), self.k0))]; fits = np.all([(w >= 0) & (w < n_) for w, n_ in zip(spot, occ.shape)], 0); striped = np.zeros(occ.shape, int); np.add.at(striped, tuple(w[fits] for w in spot), 1); striped = striped > 3
        for s in range(6):
            while s:
                open_ = np.roll(~(occ & (stage > s)), 1, 1); fall = occ & (stage > s) & open_ & striped
                if not fall.any(): break
                stage[fall] = s
            solid_ = occ & (stage > s); held = solid_ & back
            while True:
                more = held.copy()
                for axis in range(3): more |= np.roll(held, 1, axis) | np.roll(held, -1, axis)
                more &= solid_
                if more.sum() == held.sum(): break
                held = more
            stage[solid_ & ~held] = s
        self.stage = stage[np.ix_(*maps)]
    def build(self, stage, haze, light):
        occ = self.occ & (self.stage > stage); view = self.view
        def paint(i, j, k, top):
            px, pz = self.X[i, j], (k + self.k0 + .5) * self.v; f = self.tone[i, j, k][:, None]; up = pz + 20 * (noise(px, pz * 0, 240, 44) - .5) + 8 * (noise(px, pz * 0, 60, 46) - .5); col = np.zeros((len(px), 3)); low = -999
            plain = lin(LAYERS[2][1]) * f + lin(LAYERS[2][2]) * (1 - f); quiet = (np.clip((view['quiet'] - px) / 40, 0, 1) * (up > 60))[:, None]
            for to, a, b in LAYERS: here = (up >= low) & (up < to); low = to; own = lin(a) * f + lin(b) * (1 - f); col[here] = (own * (1 - quiet) + plain * quiet)[here]
            col = col * (.94 + .12 * noise(px, pz, 7, 47, 6)[:, None]); sheen = .34 * (1 - .6 * quiet); col = col * (1 - sheen) + lin(light) * sheen if top else col
            fresh = np.clip((self.deep[i, j, k] - 10) / 26, 0, 1)[:, None]; return col * (1 - .45 * fresh)                      # rock that was inside a moment ago is darker
        o = shell('rock', occ, paint, self.i0, self.j0, hazy('rock', haze, 60, 420, .5, .2, 26), self.v); o.location.z = self.k0 * self.v; return o          # it reaches below the water

def beach(view, rock):
    """A strip of sand where the rock meets the water, and under the skull once the rock is gone. Returns where it begins at every x."""
    X, Y, v = rock.X, rock.Y, rock.v; base = -rock.k0; low = rock.occ[:, :, base:base + 6].any(2); bins = ((X - X.min()) / 6).astype(int); front = np.full(bins.max() + 1, 60.); np.minimum.at(front, bins[low], Y[low])
    pad = np.pad(front, 6, 'edge'); front = np.array([pad[i:i + 13].min() for i in range(len(front))]); pad = np.pad(front, 5, 'edge'); front = np.convolve(pad, np.ones(11) / 11, 'valid')      # smooth, and always in front of the rock
    f = front[bins]; rng = np.random.default_rng(12); wave = 9 + 9 * noise(X, X * 0, 150, 61) + 4 * noise(X, X * 0, 40, 62); top = (wave - Y * math.sin(P)) / math.cos(P) - .5 * np.maximum(0, f - 2 - Y) + 3 * (rng.random(X.shape) - .5)
    k0 = -6; n = int((top[Y > f - 46].max() + 9) / v) + 2 - k0; z = (np.arange(n) + k0 + .5) * v; occ = (z[None, None] < top[..., None]) & ((Y > f - 46) & (Y < np.maximum(f + 40, 62)))[..., None]; tone = rng.random(occ.shape); odd = rng.random(occ.shape)
    dry, wet, stone = [lin(c) for c in (('#d6b073', '#a88450', '#6f9a86') if NIGHT else ('#ffe4ae', '#e6bb7a', '#8ecbab'))]
    def paint(i, j, k, up):
        t = tone[i, j, k][:, None]; col = dry * (.82 + .3 * t); low_ = np.clip((9 - ((k + k0 + .5) * v * math.cos(P) + Y[i, j] * math.sin(P))) / 9, 0, 1)[:, None]; col = col * (1 - .8 * low_) + wet * (.85 + .3 * t) * .8 * low_
        some = odd[i, j, k] < .025; col[some] = stone * (.8 + .4 * t[some]); return col * (1. if up else .8)
    o = shell('sand', occ, paint, rock.i0, rock.j0, paint_material('sand', .95, 0), v); o.location.z = k0 * v; return lambda x: float(front[int((x - X.min()) / 6)])

def shovel(x, front):
    """Somebody has been digging here."""
    b = Blocks(); wood, steel, grip = ('#c98a4b', '#a86f38'), ('#c3d2de', '#8ea2b3'), ('#ef5540', '#c93f2d')
    b.fill((-4, 4), (0, 0), (2, 9), steel); b.fill((-3, 3), (0, 0), (0, 1), steel); b.fill((-2, 2), (-1, 0), (10, 11), steel); b.fill((-1, 0), (-1, 0), (10, 30), wood); b.fill((-4, 3), (-1, 0), (36, 37), grip); b.fill((-4, -3), (-1, 0), (31, 36), grip); b.fill((2, 3), (-1, 0), (31, 36), grip); b.fill((-3, 2), (-1, 0), (30, 31), grip)
    o = solid('shovel', b, paint_material('shovel', .5, .3), (0, 0, 0), 2.5); y = front(x) - 20; o.location = (x, y, (4 - y * math.sin(P)) / math.cos(P) - 15); o.rotation_euler = (0, math.radians(11), T)

def lamp(at, light, power, size=40):
    """A soft light that shines every way."""
    d = bpy.data.lights.new('lamp', 'POINT'); d.energy = power; d.color = lin(light); d.shadow_soft_size = size; o = bpy.data.objects.new('lamp', d); o.location = at; bpy.context.scene.collection.objects.link(o); return o

def lantern(at, y):
    """The light somebody left on for the dig. It hangs on a cord."""
    x, z = at; b = Blocks(); iron = ('#33405c', '#28344e'); b.fill((-3, 3), (-3, 3), (0, 0), iron); b.fill((-3, 3), (-3, 3), (7, 7), iron); b.fill((-2, 2), (-2, 2), (8, 8), iron); b.fill((0, 0), (0, 0), (9, 90), iron)
    for i in (-3, 3):
        for j in (-3, 3): b.fill((i, i), (j, j), (1, 6), iron)
    lit = solid('flame', Blocks().fill((-2, 2), (-2, 2), (1, 6), '#ffbf57'), paint_material('flame', .9, 0, emit=1.15 if NIGHT else 1.3), (.5, .5, 0), 2.4); o = solid('lantern', b, paint_material('lantern', .6, .2), (.5, .5, 0), 2.4)
    for p in (lit, o): p.location = (x, y, z); p.rotation_euler[2] = T
    lamp((x, y - 20, z + 6), '#ffcf96', 4.5e5 if NIGHT else 1.6e5, 12); return x, (z + 8.4) * math.cos(P) + y * math.sin(P)

if __name__ == '__main__':
    t0 = time.time(); path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'wide'; stages = [int(s) for s in sys.argv[5:]] or list(range(10)); view = VIEWS[what]; tag = '' if what == 'wide' else '-tall'
    reset(); skull = Skull(view); wall = Rock(view, skull); wide, high = view['size']
    if NIGHT: world([(0, '#4aa39c'), (.5, '#2a7a78'), (1, '#1c5a5e')], 1.15); sun((.42, -.72, .8), '#ffe2b4', 1.6, 10)
    else: world([(0, '#d6fbf8'), (.4, '#9fe2ee'), (1, '#62b6da')], .72); sun((.42, -.72, .8), '#fff4dc', 1.7, 10)
    parts = skull.build(); shovel(view['shovel'], beach(view, wall)); light = lantern(view['lantern'], skull.front - 52); bones = bpy.data.collections.new('bones'); [bones.objects.link(o) for o in parts.values()]
    warm = lamp((skull.tip - 36 * skull.way, skull.front - 170, 150), '#ffd09a' if NIGHT else '#ffe2bc', (1.25e6 if NIGHT else 6e5) * (1 if skull.way > 0 else 1.3), 60); warm.light_linking.receiver_collection = bones                         # so the bones stand out from the rock
    left, right = max(0, skull.x.min() - 40), min(wide, skull.x.max() + 40); left, right = math.floor(left / 2) * 2, math.ceil(right / 2) * 2; region = (left, 0, right - left, high)
    joint, eye = skull.screen(JOINT[0], 0, JOINT[1]), skull.screen(61.5, -15, 66.5); open(f'{path}/dig{tag}.json', 'w').write(json.dumps(dict(region=region, joint=joint, eye=eye, light=light, size=(wide, high), pieces=[[float(f(v[skull.piece == s])) for v in (skull.x, skull.up) for f in (np.min, np.max)] for s in range(1, 6)])))
    print('built', round(time.time() - t0, 1), 'region', region)
    for stage in stages:
        old = bpy.data.objects.get('rock')
        if old: bpy.data.objects.remove(old)
        o = wall.build(min(stage, 5), '#1c5c60' if NIGHT else '#a4f0da', '#4fae9e' if NIGHT else '#98f0d7')
        parts['jaw'].hide_render = stage in (6, 8); o.is_holdout = stage > 6; parts['head'].visible_camera = stage not in (7, 9); parts['jaw'].visible_camera = stage < 8                      # the rock still hides the far side of the skull, and the sand under it, where it is dark
        for name in ('sand', 'shovel'): bpy.data.objects[name].visible_camera = stage not in (7, 8)
        for name in ('lantern', 'flame'): bpy.data.objects[name].visible_camera = stage < 7
        camera(*((0, 0, wide, high) if stage in (0, 9) else region), q); shoot(f'{path}/dig{tag}-{stage}.png', spp); print('stage', stage, round(time.time() - t0, 1), flush=True)
