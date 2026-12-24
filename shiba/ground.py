"""Tools for building scenery out of blocks. The blocks stand at 45 degrees, so we see two sides of each. 1 unit = 1 pixel."""
import sys, math, time
from vox import *
LONG = 1200                     # a strip that scrolls repeats after this many units
V = 2.5 * math.sqrt(2)          # size of a block
A = LONG / 2.5                  # one period, counted in half blocks

def noise(x, y, cell, seed, cy=None):
    """Smooth random hills between 0 and 1 that repeat every LONG in x."""
    cy = cy or cell
    nx = max(1, round(LONG / cell)); rng = np.random.default_rng(seed); table = rng.random((nx, 512))
    u, v = np.asarray(x) / LONG * nx, np.asarray(y) / cy
    i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    f = lambda p, q: table[p % nx, q % 512]
    return (f(i, j) * (1 - a) + f(i + 1, j) * a) * (1 - b) + (f(i, j + 1) * (1 - a) + f(i + 1, j + 1) * a) * b

def terrain(name, occ, top, side, i0, j0, material, v=V):
    """occ[i, j, k] says where the blocks are. top and side give a color for every block."""
    verts, cols = [], []
    q = v / math.sqrt(2)
    for n, corners in SIDES:
        if n == (0, 0, -1): continue
        nb = np.zeros_like(occ)
        src = tuple(slice(max(0, d), None if d >= 0 else d) for d in n); dst = tuple(slice(max(0, -d), None if d <= 0 else -d) for d in n)
        nb[dst] = occ[src]
        idx = np.argwhere(occ & ~nb)
        if n[2] == 0: idx = idx[(idx[:, 0] > 0) & (idx[:, 1] > 0) & (idx[:, 0] < occ.shape[0] - 1) & (idx[:, 1] < occ.shape[1] - 1)]
        c = (idx[:, None, :] + np.array(corners)[None]).astype(np.float32)
        gi, gj = c[..., 0] + i0, c[..., 1] + j0
        verts.append(np.stack([(gi - gj) * q, (gi + gj) * q, c[..., 2] * v], -1))
        cols.append((top if n[2] else side)[idx[:, 0], idx[:, 1], idx[:, 2]])
    return mesh(name, np.concatenate(verts), np.concatenate(cols), material)

def hazy(name, haze, start, end, most, low=0.0, low_height=30.0):
    """A matte paint that fades into the haze with distance, and close to the water."""
    m = paint_material(name, 0.9, 0)
    t = m.node_tree; p = t.nodes['Principled BSDF']; out = t.nodes['Material Output']
    geo = t.nodes.new('ShaderNodeNewGeometry'); xyz = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['Position'], xyz.inputs[0])
    far = t.nodes.new('ShaderNodeMapRange'); t.links.new(xyz.outputs['Y'], far.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (start, end, 0, most)): far.inputs[k].default_value = v
    mist = t.nodes.new('ShaderNodeMapRange'); t.links.new(xyz.outputs['Z'], mist.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (0, low_height, low, 0)): mist.inputs[k].default_value = v
    add = t.nodes.new('ShaderNodeMath'); add.use_clamp = True; t.links.new(far.outputs[0], add.inputs[0]); t.links.new(mist.outputs[0], add.inputs[1])
    e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(haze), 1)
    mix = t.nodes.new('ShaderNodeMixShader'); t.links.new(add.outputs[0], mix.inputs[0]); t.links.new(p.outputs[0], mix.inputs[1]); t.links.new(e.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

def lattice(x0, x1, y0, y1, v=V):
    """The columns of blocks that cover this piece of ground: first i, first j, and x and y of every column."""
    q = v / math.sqrt(2); i0, i1 = int((x0 + y0) / q / 2) - 1, int((x1 + y1) / q / 2) + 2; j0, j1 = int((y0 - x1) / q / 2) - 1, int((y1 - x0) / q / 2) + 2
    gi, gj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing='ij'); return i0, j0, (gi - gj) * q, (gi + gj + 1) * q

def cells(x, y, size, seed, wide=None):
    """Splits the ground into patches. Gives every spot the random number (0 to 1) of its patch, and how close it is to a crack (0 to 1)."""
    rng = np.random.default_rng(seed); u, v = np.asarray(x) / size, np.asarray(y) / size; i, j = np.floor(u).astype(int), np.floor(v).astype(int); m = max(1, round(wide / size)) if wide else 512
    px, py, val = rng.random((3, m, 512)); best = np.full(u.shape, 9.0); second = best.copy(); out = np.zeros(u.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = (i + a) % m, (j + b) % 512; d = np.hypot(i + a + px[p, q] - u, j + b + py[p, q] - v); near = d < best
            second = np.where(near, best, np.minimum(second, d)); out = np.where(near, val[p, q], out); best = np.where(near, d, best)
    return out, np.clip(1 - (second - best) * 4, 0, 1)

def shell(name, occ, paint, i0, j0, material, v=V):
    """Like terrain, but only makes the sides we can see from the front, and asks paint(i, j, k, up) for the color of just those blocks."""
    q, verts, cols = v / math.sqrt(2), [], []
    for n, corners in SIDES:
        if n not in ((-1, 0, 0), (0, -1, 0), (0, 0, 1)): continue
        nb = np.zeros_like(occ); src = tuple(slice(max(0, d), None if d >= 0 else d) for d in n); dst = tuple(slice(max(0, -d), None if d <= 0 else -d) for d in n); nb[dst] = occ[src]
        i, j, k = np.nonzero(occ & ~nb); ok = (i > 0) & (j > 0) & (k < occ.shape[2] - 1); i, j, k = i[ok], j[ok], k[ok]
        c = np.stack([i, j, k], -1)[:, None, :].astype(np.float32) + np.array(corners, np.float32)[None]; a, b = c[..., 0] + i0, c[..., 1] + j0
        verts.append(np.stack([(a - b) * q, (a + b) * q, c[..., 2] * v], -1)); cols.append(paint(i, j, k, n[2] > 0))
    return mesh(name, np.concatenate(verts), np.concatenate(cols), material)
