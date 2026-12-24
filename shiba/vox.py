"""Models made of colored cubes, and a camera to look at them with. Runs inside Blender's Python (bpy)."""
import math, os
import bpy
import numpy as np
from mathutils import Matrix, Vector

NIGHT = os.environ.get('TIME') == 'night'
PITCH = 10  # how far we look down, in degrees
SUN = (-0.5, -0.75, 0.7) if NIGHT else (0.55, -0.75, 0.62)  # where the sun is, and at night the moon
SKY = [(0.0, '#4f86b8'), (0.15, '#2f5f98'), (0.5, '#1b3f78'), (1.0, '#122c5c')] if NIGHT else [(0.0, '#fff0cf'), (0.12, '#d3ecff'), (0.45, '#7cc3f7'), (1.0, '#3f93ea')]

def lin(hexcolor):
    c = np.array([int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

class Blocks:
    """A small model. Each cell holds a color, or a pair (front color, color of the other sides)."""
    def __init__(self): self.cells = {}
    def get(self, x, y, z): return self.cells.get((x, y, z))
    def set(self, x, y, z, c):
        if c is None: self.cells.pop((x, y, z), None)
        else: self.cells[(x, y, z)] = c
    def fill(self, xs, ys, zs, c):
        for x in range(xs[0], xs[1] + 1):
            for y in range(ys[0], ys[1] + 1):
                for z in range(zs[0], zs[1] + 1): self.set(x, y, z, c)
        return self
    def paint(self, box, pick):
        """pick(x, y, z, now) returns a color, or None to leave the cell alone."""
        (x0, x1), (y0, y1), (z0, z1) = box
        new = {}
        for z in range(z0, z1):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    c = pick(x, y, z, self.get(x, y, z))
                    if c is not None: new[(x, y, z)] = c
        self.cells.update(new)
        return self

# For each side of a cube: which way it faces, and its four corners seen from outside.
SIDES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
         ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
         ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]

def mesh(name, verts, colors, material):
    """verts: (quads, 4, 3), colors: (quads, 3) in linear light."""
    n = len(verts)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * 4); me.vertices.foreach_set('co', np.asarray(verts, np.float32).ravel())
    me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4, dtype=np.int32))
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    rgba = np.ones((n, 4, 4), np.float32); rgba[:, :, :3] = np.asarray(colors)[:, None, :]
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', rgba.ravel())
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def solid(name, blocks, material, pivot=(0, 0, 0), size=1.0, grain=0.03, seed=1):
    """Turn Blocks into an object whose origin is at `pivot`."""
    rng = np.random.default_rng(seed)
    verts, cols, cache = [], [], {}
    tone = {p: 1 + grain * rng.uniform(-1, 1) for p in blocks.cells}
    for (x, y, z), c in blocks.cells.items():
        for (n, corners) in SIDES:
            if (x + n[0], y + n[1], z + n[2]) in blocks.cells: continue
            h = c if isinstance(c, str) else c[0] if n == (0, -1, 0) else c[1]
            if h not in cache: cache[h] = lin(h)
            verts.append([[(x + a - pivot[0]) * size, (y + b - pivot[1]) * size, (z + d - pivot[2]) * size] for a, b, d in corners])
            cols.append(cache[h] * tone[(x, y, z)])
    return mesh(name, np.array(verts), np.array(cols), material)

def paint_material(name='paint', rough=0.75, bevel=0.14, sss=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; p = t.nodes['Principled BSDF']
    a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'
    t.links.new(a.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.35
    if bevel:
        b = t.nodes.new('ShaderNodeBevel'); b.samples = 6; b.inputs['Radius'].default_value = bevel
        t.links.new(b.outputs['Normal'], p.inputs['Normal'])
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (1, 0.6, 0.35); p.inputs['Subsurface Scale'].default_value = 1.0
    if emit:
        t.links.new(a.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 4; s.cycles.transparent_max_bounces = 64
    s.render.film_transparent = True
    s.view_settings.view_transform = 'Standard'
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    return s

def world(stops, strength=1.0):
    """Light from the sky: stops are (height from 0 at the horizon to 1 overhead, color)."""
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True
    t = w.node_tree
    tc = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(tc.outputs['Generated'], sx.inputs[0]); t.links.new(sx.outputs['Z'], r.inputs[0]); t.links.new(r.outputs[0], t.nodes['Background'].inputs[0])
    t.nodes['Background'].inputs[1].default_value = strength
    e = r.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        k = e[i] if i < 2 else e.new(p)
        k.position = p; k.color = (*lin(c), 1)
    return w

def sun(direction, color, power, soft=6):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = power; d.color = lin(color); d.angle = math.radians(soft)
    o = bpy.data.objects.new('sun', d); o.rotation_euler = Vector(direction).to_track_quat('Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o

def camera(left, bottom, wide, high, scale=2, unit=1.0, pitch=PITCH):
    """Look at the rectangle [left, left+wide] x [bottom, bottom+high], in units on the screen. One unit becomes unit*scale pixels."""
    s = bpy.context.scene
    c = bpy.data.objects.get('cam')
    if not c:
        c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c)
    c.data.type = 'ORTHO'; c.data.sensor_fit = 'HORIZONTAL'; c.data.ortho_scale = wide; c.data.clip_end = 20000
    p = math.radians(pitch)
    look = Vector((0, math.cos(p), -math.sin(p))); up = Vector((0, math.sin(p), math.cos(p)))
    c.location = Vector((left + wide / 2, 0, 0)) + up * (bottom + high / 2) - look * 5000
    c.rotation_euler = (math.pi / 2 - p, 0, 0)
    s.camera = c
    s.render.resolution_x = round(wide * unit * scale); s.render.resolution_y = round(high * unit * scale); s.render.resolution_percentage = 100

def shoot(path, samples=64):
    s = bpy.context.scene
    s.cycles.samples = samples; s.render.filepath = path
    bpy.ops.render.render(write_still=True)
