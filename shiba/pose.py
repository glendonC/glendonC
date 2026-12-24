"""Poses the shiba. 1 unit = 1 pixel, the ground is at z = 0, the dog looks toward -y before it is turned."""
import sys
from vox import *; import dog

def shiba(size, yaw, tip=0, lift=0.0, legs=((0, 0),) * 4, head=dict(), tail=dict(), eyes='open', parts=('body', 'head', 'tail', 'legs'), on_ground=True, stretch=1.0, **face):
    """yaw turns the dog (90 = toward the right), tip lowers its front end.
    legs: (upper, lower) swing for front near, front far, back near, back far. Plus is backward."""
    s = bpy.context.scene; fur = paint_material('fur', 0.78, 0.14 * size)
    def empty(name, parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
        o = bpy.data.objects.new(name, None); s.collection.objects.link(o); o.parent = parent; o.location = at; o.rotation_euler = [math.radians(a) for a in turn]; return o
    root = empty('dog', turn=(0, 0, yaw)); root.scale = (size, size * stretch, size / stretch ** 0.5)
    hips = empty('hips', root, (0, 17, 0), (tip, 0, 0)); frame = empty('frame', hips, (0, -17, 0))
    made = []
    def add(name, blocks, pivot, at, turn=(0, 0, 0), parent=frame, scale=1.0):
        o = solid(name, blocks, fur, pivot, scale); o.parent = parent; o.location = at; o.rotation_euler = [math.radians(a) for a in turn]; made.append(o); return o
    if 'body' in parts: add('body', dog.body(), (0, 14, 0), (0, 0, -2.6), (3, 0, 0))
    if 'head' in parts:
        x, y, z = head.get('at', (0, -7, -1.6))
        neck = empty('neck', frame, (x, y, z), (-tip + head.get('tip', 0), 0, 0)); turn_ = empty('turn', neck, turn=(0, 0, head.get('yaw', 0)))
        add('head', dog.head(eyes, **face), (14, 17, 0), (0, 0, 0), (0, head.get('roll', 0), 0), turn_)
    if 'tail' in parts: add('tail', dog.tail(), dog.TAIL, tail.get('at', (0, 21, -4.5)), (tail.get('tip', 6), tail.get('wag', 0), -70), scale=0.95)
    feet = []
    if 'legs' in parts:
        for (x, y), (up, low) in zip(((7, -4), (-7, -4), (7.5, 17), (-7.5, 17)), legs):
            u = add('thigh', dog.thigh(), (0, 0, 0), (x, y, -13.4), (up - tip, 0, 0))
            feet.append(add('shin', dog.shin(), (0, 0, 0), (0, 0, -7), (low, 0, 0), u))
    if on_ground and feet:  # put the lowest paw on the ground
        bpy.context.view_layer.update()
        low = min((np.array(o.matrix_world)[2, :3] @ np.array([v.co for v in o.data.vertices]).T).min() + o.matrix_world[2][3] for o in feet)
        root.location.z = -low + lift * size
    return root
