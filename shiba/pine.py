"""Three pines for the meadow, each with its shadow. Usage: pine.py folder scale samples"""
import sys
from vox import *
BOX = (-52, -14, 104, 104)      # left, bottom, width, height

def floor_shadow():
    """The shadow on the ground, without the ground."""
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('floor', me); bpy.context.scene.collection.objects.link(o); o.is_shadow_catcher = True

def pine(n):
    leaf = [('#3d9a6b', '#2f7d5b'), ('#55ad70', '#3c8f63'), ('#469f63', '#33845a')][n]
    rows = [[4, 4, 3, 3, 4, 3, 3, 2, 3, 2, 2, 1, 2, 1, 1, 0, 0], [3, 3, 2, 3, 2, 2, 1, 2, 1, 1, 0, 0], [5, 4, 4, 3, 4, 4, 3, 3, 2, 3, 2, 2, 2, 1, 2, 1, 1, 0, 0, 0]][n]; b = Blocks()
    b.fill((0, 0), (0, 0), (0, 2), '#8a6248')
    for z, r in enumerate(rows):
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if abs(x) + abs(y) <= r + (r > 1): b.set(x, y, 3 + z, leaf[0] if abs(x) + abs(y) == r + (r > 1) else leaf[1])
    o = solid('pine', b, paint_material('pine', 0.9, 0), (0.5, 0.5, 0), 3.9, grain=0.08); o.rotation_euler[2] = math.radians(45)

if __name__ == '__main__':
    path, q, spp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    for n in range(3):
        reset(); world(SKY, 1.05 if NIGHT else 0.95); sun((0.42, -0.72, 0.9 if NIGHT else 1.0), *(('#ffe6c6', 1.7, 8) if NIGHT else ('#ffeecb', 2.8, 8)))
        floor_shadow(); pine(n); camera(*BOX, q); shoot(f'{path}/pine-{n}.png', spp)
