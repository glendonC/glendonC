"""One hop of the shiba, picture by picture. The head is separate, so it can make its own faces.
Usage: hop.py folder scale samples [job...]   Jobs: hop:<pose>, face:<face>, or whole:<pose> for a look at all of it.
"moon" as the first job lights it from the left, where the moon is, and puts moon- in front of the names. necks.json says where its head goes."""
import json
from pose import *
SIZE, YAW, FACE = 2.9, 58, 27
HOP, HEAD = (-120, -26, 240, 210), (-62, -14, 124, 122)          # left, bottom, width, height, from between its paws, and from its neck
# front end down, front legs, back legs, tail, lift (None = paws on the floor), taller or flatter, head
POSES = {
  'land':   (9,   ((-24, 8), (-16, 6)),    ((-34, 46), (-26, 40)), 20,  None, 1.02, 0),
  'squash': (3,   ((36, -46), (42, -52)),  ((-42, 64), (-38, 60)), -14, None, 0.96, -2.2),
  'deep':   (1,   ((54, -66), (58, -70)),  ((-58, 88), (-54, 84)), -26, None, 0.92, -4.0),
  'up':     (-1,  ((0, 2), (-4, 4)),       ((-2, 6), (4, 2)),      6,   None, 1.03, 0.6),
  'stand':  (0,   ((3, 0), (-3, 2)),       ((-8, 14), (0, 8)),     0,   None, 1.0, 0),
  'crouch': (-3,  ((26, -33), (31, -38)),  ((-50, 76), (-46, 72)), -10, None, 0.95, -2.0),
  'launch': (-19, ((-46, 34), (-30, 26)),  ((40, 6), (30, 12)),    16,  None, 1.05, 0),
  'rise':   (-15, ((-66, 40), (-50, 34)),  ((56, 12), (46, 18)),   24,  5.0,  1.05, 0),
  'top':    (-2,  ((-48, 66), (-36, 58)),  ((-20, 66), (-8, 60)),  8,   5.5,  1.0, 0.8),
  'fall':   (10,  ((-36, 14), (-26, 12)),  ((8, 50), (20, 44)),    -22, 3.5,  1.02, 1.4) }
FACES = dict(open=dict(), shut=dict(eyes='shut'), happy=dict(eyes='happy'), air=dict(ears=0.75, flap=0.3), wow=dict(eyes='happy', hang=True), oops=dict(eyes='half', yaw=-46, tip=6))

def light(moon=False):
    if moon: world([(0, '#6f8fc4'), (.5, '#4a6aa6'), (1, '#33508a')], .8); sun((-.6, -.62, .7), '#ffedd0', 2.3, 6)
    elif NIGHT: world(SKY, 1.05); sun((0.42, -0.72, 0.9), '#ffe6c6', 1.7, 8)
    else: world(SKY, 0.95); sun((0.42, -0.72, 1.0), '#ffeecb', 2.7, 8)

def screen(p): c, s = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH)); return round(p[0], 2), round(p[2] * c + p[1] * s, 2)

def hop(name, face='open', parts=('body', 'legs', 'tail', 'head')):
    tip, fore, back, tail, lift, tall, nod = POSES[name]
    f = dict(FACES[face]); yaw = f.pop('yaw', FACE); down = f.pop('tip', 0); eyes = f.pop('eyes', 'open')
    root = shiba(SIZE, YAW, tip, 0, (*fore, *back), dict(yaw=yaw - YAW, tip=down, at=(0, -8, -1.0 + nod)), dict(tip=tail - 6), eyes, parts, on_ground=lift is None, stretch=1 / tall, **f)
    if lift is not None: root.location.z = (stand_height() + lift) * SIZE
    c = math.cos(math.radians(YAW)); s = math.sin(math.radians(YAW)); root.location.x += 6.5 * SIZE * s; root.location.y -= 6.5 * SIZE * c       # its middle, not its shoulders, stands on the spot
    bpy.context.view_layer.update(); return root

TALL = []
def stand_height():
    """How high its middle is when it just stands there, in blocks."""
    if not TALL:
        keep = set(bpy.data.objects); r = shiba(SIZE, YAW, 0, 0, (*POSES['stand'][1], *POSES['stand'][2]), parts=('legs',)); TALL.append(r.location.z / SIZE)
        for o in set(bpy.data.objects) - keep: bpy.data.objects.remove(o)
    return TALL[0]

if __name__ == '__main__':
    path, q, spp, jobs = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4:] or [f'hop:{p}' for p in POSES] + [f'face:{f}' for f in FACES]; necks = {}
    moon = jobs[0] == 'moon'; tag = 'moon-' if moon else ''; jobs = (jobs[1:] or [f'hop:{p}' for p in POSES] + [f'face:{f}' for f in FACES]) if moon else jobs
    for job in jobs:
        kind, arg = job.split(':'); s = reset(); light(moon)
        if kind == 'hop':
            hop(arg); neck = [o for o in bpy.data.objects if o.name.startswith('neck')][-1]; necks[arg] = screen(neck.matrix_world.translation)
            for o in bpy.data.objects:
                if o.name.startswith('head'): o.visible_camera = False; o.scale = (0.8, 0.8, 0.8); o.location.z += 3.2      # a slightly smaller head still throws its shadow
            camera(*HOP, q); shoot(f'{path}/{tag}hop-{arg}.png', spp)
        if kind == 'face':
            f = dict(FACES[arg]); yaw = f.pop('yaw', FACE); tip = f.pop('tip', 0); eyes = f.pop('eyes', 'open')
            shiba(SIZE, YAW, 0, 0, head=dict(yaw=yaw - YAW, tip=tip, at=(0, 0, 0)), eyes=eyes, parts=('head',), on_ground=False, **f)
            camera(*HEAD, q); shoot(f'{path}/{tag}face-{arg}.png', spp)
        if kind == 'whole': hop(*arg.split('+')); camera(*HOP, q); shoot(f'{path}/whole-{arg}.png', spp)
    if len(necks) == len(POSES): open(f'{path}/necks.json', 'w').write(json.dumps(necks))
