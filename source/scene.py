# SPDX-License-Identifier: GPL-3.0-or-later
"""The stage for every exercise: the figure, its joints, its hands and feet, and simple shapes for equipment.

World: metres, Z up. The lifter faces -Y, the lifter's left is +X. Angles are in degrees.

An exercise is two functions in one of the modules of `exercises/`:
    build_<key>(self)      makes the equipment, once
    pose_<key>(self, p)    puts the body and the moving equipment in place; p runs from 0 (start of the rep) to 1 (the far end)

Everything is worked out from the lengths and the skin of the figure that is loaded, never from fixed coordinates of joints,
so the same code fits another body.
"""
import json
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

FIGURE = Path(__file__).resolve().parent / 'figure.blend'
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
rad = math.radians

# The tempo of a rep: (seconds, p at the end of that stretch).
DOWN_FIRST = [(2.0, 1), (.12, 1), (1.0, 0), (.48, 0)]     # lower, turn, press, wait
UP_FIRST = [(1.0, 1), (.24, 1), (2.0, 0), (.36, 0)]       # lift, hold, lower, turn
HOLD = [(2.2, .5), (.5, 1.), (2.2, .5), (.5, 0.)]         # nothing moves but the breath

FINGERS = ('index', 'middle', 'ring', 'pinky')
CURL = {'index': (58, 78, 48), 'middle': (62, 80, 50), 'ring': (64, 82, 50), 'pinky': (66, 80, 50)}   # a closed hand, per finger joint


def update():
    bpy.context.view_layer.update()


def positions(o):
    """Where the points of an object are now, with its pose and modifiers."""
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    ev.to_mesh_clear()
    m = np.array(o.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def frame3(y, h):
    """Rotation whose Y axis is y and whose X axis is h made square to it."""
    y = y.normalized()
    h = (h - y * h.dot(y)).normalized()
    return Matrix((h, y, h.cross(y))).transposed()


def rounded(x, at, v, width=.07):
    """A soft curve near the points (at, v): straight lines between them, with the corners taken off."""
    d = np.linspace(-.16, .16, 33)
    w = np.exp(-(d / width) ** 2 / 2)
    v = np.concatenate([[v[0] - (v[1] - v[0])], v, [v[-1] + (v[-1] - v[-2])]])
    at = np.concatenate([[at[0] - (at[1] - at[0])], at, [at[-1] + (at[-1] - at[-2])]])
    return (np.interp(x[:, None] + d, at, v) * w).sum(1) / w.sum()


def soft(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


class Scene:
    def __init__(self, key, spec):
        bpy.ops.wm.open_mainfile(filepath=str(FIGURE))
        self.key, self.spec = key, spec
        self.sc = bpy.context.scene
        self.rig = bpy.data.objects['Rig']
        self.body = bpy.data.objects['Figure']
        self.shoes = [bpy.data.objects[f'{n} {s}'] for n in ('Shoe', 'Sole') for s in 'lr']
        # What depends on the body rather than on the exercise: how it lies on a bench, how far it leans back, how wide it grips.
        self.fit = json.loads(self.sc['fit'])
        self.GRIP = self.fit['grip']
        self.gear = []            # rigid equipment: (object, material name)
        self.moving = {}          # name -> root empties that move with the rep
        self.cables = []          # straight pieces that are stretched between two points in every pose
        bpy.context.view_layer.objects.active = self.rig
        if self.rig.mode != 'POSE':
            bpy.ops.object.mode_set(mode='POSE')
        for p in self.rig.pose.bones:
            p.rotation_mode = 'QUATERNION'
        b = self.rig.data.bones
        self.hinge = {}           # the axis of every knee and elbow
        for s in 'lr':
            for up, lo in (('upperarm', 'lowerarm'), ('thigh', 'calf')):
                u, l = b[f'{up}_{s}'], b[f'{lo}_{s}']
                self.hinge[f'{up}_{s}'] = self.hinge[f'{lo}_{s}'] = \
                    (u.tail_local - u.head_local).cross(l.tail_local - l.head_local).normalized()
        self.hip0 = (b['thigh_l'].head_local + b['thigh_r'].head_local) / 2
        self._grips()
        getattr(self, 'build_' + key)()
        self.pose(0)

    def pose(self, p):
        getattr(self, 'pose_' + self.key)(p)

    # --- bones --------------------------------------------------------------------------------------

    def pb(self, n):
        return self.rig.pose.bones[n]

    def head(self, n):
        return self.pb(n).head.copy()

    def reset(self):
        for p in self.rig.pose.bones:
            p.matrix_basis.identity()
        update()

    def turn(self, n, axis, deg, pivot=None):
        p = self.pb(n)
        o = p.head.copy() if pivot is None else Vector(pivot)
        p.matrix = Matrix.Translation(o) @ Matrix.Rotation(rad(deg), 4, Vector(axis).normalized()) @ Matrix.Translation(-o) @ p.matrix
        update()

    def aim(self, n, direction, hinge):
        """Point a limb bone along direction with its hinge axis along hinge, without extra twist."""
        p = self.pb(n)
        r = p.bone
        rest = frame3(r.tail_local - r.head_local, self.hinge[n])
        m = (frame3(Vector(direction), Vector(hinge)) @ rest.transposed() @ r.matrix_local.to_3x3()).to_4x4()
        m.translation = p.head
        p.matrix = m
        update()

    def limb(self, up, lo, target, pole):
        """Two-bone IK. pole is the direction the knee or elbow points."""
        s = self.head(up)
        a, b = self.pb(up).bone.length, self.pb(lo).bone.length
        v = Vector(target) - s
        d = min(v.length, (a + b) * .9985)
        v.normalize()
        x = (a * a - b * b + d * d) / (2 * d)
        h = math.sqrt(max(a * a - x * x, 1e-8))
        q = Vector(pole)
        q = (q - v * q.dot(v)).normalized()
        e, t = s + v * x + q * h, s + v * d
        hinge = (e - s).cross(t - e).normalized()
        self.aim(up, e - s, hinge)
        self.aim(lo, t - e, hinge)

    def _curl(self, side, k):
        for f in FINGERS:
            a = [self.pb(f'{f}_0{i}_{side}') for i in (1, 2, 3)]
            ax = (a[0].tail - a[0].head).cross(a[2].tail - a[2].head)
            if ax.length < 1e-7:
                continue
            for i, q in zip((1, 2, 3), CURL[f]):
                self.turn(f'{f}_0{i}_{side}', ax, q * k)

    def _thumb(self, side):
        """Lay the thumb around the bar, on top of the closed fingers."""
        cs = [sum([self.head(f'{f}_0{i}_{side}') for i in (1, 2, 3)] + [self.pb(f'{f}_03_{side}').tail], Vector()) / 4 for f in FINGERS]
        c, ax = sum(cs, Vector()) / 4, (cs[0] - cs[-1]).normalized()
        kn = sum((self.head(f'{f}_01_{side}') for f in FINGERS), Vector()) / 4 - self.head(f'hand_{side}')
        kn = (kn - ax * kn.dot(ax)).normalized()
        out = c - sum((self.head(f'{f}_01_{side}') for f in FINGERS), Vector()) / 4
        out = (out - ax * out.dot(ax) - kn * out.dot(kn)).normalized()      # from the back of the hand to the palm
        for i, q in ((1, (.052, -.022, -.030)), (2, (.036, .024, -.022)), (3, (.012, .036, .004))):
            p = self.pb(f'thumb_0{i}_{side}')
            goal = c + ax * q[0] + out * q[1] + kn * q[2]
            r = (p.tail - p.head).rotation_difference(goal - p.head)
            self.turn(p.name, r.axis, math.degrees(r.angle))

    def _grips(self):
        """Where a bar sits in the closed hand, in the hand bone's own space, and the finger pose for it."""
        self.reset()
        self.grip, self.fist, self.loose = {}, {}, {}
        for s in 'lr':
            self._curl(s, .35)
        self.loose = {p.name: p.matrix_basis.copy() for p in self.rig.pose.bones if p.name.split('_')[0] in FINGERS + ('thumb',)}
        self.reset()
        for s in 'lr':
            self._curl(s, 1)
            self._thumb(s)
            cs = [sum([self.head(f'{f}_0{i}_{s}') for i in (1, 2, 3)] + [self.pb(f'{f}_03_{s}').tail], Vector()) / 4 for f in FINGERS]
            inv = self.pb(f'hand_{s}').matrix.inverted()
            axis = (cs[0] - cs[-1]).normalized()                       # little finger to index finger
            knuckle = sum((self.head(f'{f}_01_{s}') for f in FINGERS), Vector()) / 4
            wrist = self.head(f'hand_{s}')
            self.grip[s] = (inv @ (sum(cs, Vector()) / 4), (inv.to_3x3() @ axis).normalized(), (inv.to_3x3() @ (knuckle - wrist)).normalized())
        self.fist = {p.name: p.matrix_basis.copy() for p in self.rig.pose.bones if p.name.split('_')[0] in FINGERS + ('thumb',)}
        self.reset()

    def fingers(self, side, table):
        for n, m in table.items():
            if n.endswith('_' + side):
                self.pb(n).matrix_basis = m
        update()

    def hold(self, side, at, axis, up, pole, follow=0.0):
        """Close the hand around `at`: bar axis `axis` (little finger to index), wrist-to-knuckle direction `up`.
        follow > 0 turns the hand toward the line of the forearm, which keeps the wrist straight."""
        c, ax, kn = self.grip[side]
        self.fingers(side, self.fist)
        want = Vector(axis).normalized()
        up = Vector(up)
        up = (up - want * up.dot(want)).normalized()
        for _ in range(4 if follow else 1):
            r = frame3(want, up) @ frame3(ax, kn).transposed()     # the axis is exact
            self.limb(f'upperarm_{side}', f'lowerarm_{side}', Vector(at) - r @ c, pole)
            fore = self.pb(f'lowerarm_{side}').tail - self.pb(f'lowerarm_{side}').head
            fore = (fore - want * fore.dot(want)).normalized()
            goal = (Vector(up) * (1 - follow) + fore * follow).normalized()
            if follow:
                up_now = goal
                r = frame3(want, up_now) @ frame3(ax, kn).transposed()
                self.limb(f'upperarm_{side}', f'lowerarm_{side}', Vector(at) - r @ c, pole)
        # Share the forearm's roll between elbow and wrist, as the two forearm bones do.
        lo, ha = self.pb(f'lowerarm_{side}'), self.pb(f'hand_{side}')
        along = (lo.tail - lo.head).normalized()
        have, want = ha.matrix.to_3x3() @ ax, r @ ax
        a, b = (have - along * have.dot(along)), (want - along * want.dot(along))
        if a.length > .05 and b.length > .05:
            ang = math.degrees(math.atan2(a.cross(b).dot(along), a.dot(b)))
            self.turn(lo.name, along, ang * .55)
        m = r.to_4x4()
        m.translation = ha.head
        ha.matrix = m
        update()

    def feet(self, ankles, toe, pole_up=.0):
        """Both feet flat on the floor: ankles = (half the distance between them, y), toes turned out by `toe`."""
        for s, sx in (('l', 1), ('r', -1)):
            rest = self.pb(f'foot_{s}').bone
            a = Vector((sx * ankles[0], ankles[1], rest.head_local.z))
            out = rad(toe)
            d = Vector((sx * math.sin(out), -math.cos(out), pole_up))
            self.limb(f'thigh_{s}', f'calf_{s}', a, d)
            f = self.pb(f'foot_{s}')
            m = (Matrix.Rotation(rad(sx * toe), 3, 'Z') @ rest.matrix_local.to_3x3()).to_4x4()
            m.translation = f.head
            f.matrix = m
            update()

    def trunk(self, hip, lean):
        """Place the pelvis with the hip joints at `hip`; lean > 0 tips forward. The spine keeps its curve."""
        p = self.pb('pelvis')
        r = Matrix.Rotation(rad(lean), 4, 'X')
        p.matrix = Matrix.Translation(Vector(hip)) @ r @ Matrix.Translation(-self.hip0) @ p.bone.matrix_local
        update()

    # --- equipment ----------------------------------------------------------------------------------

    def part(self, name, mat, parent=None, build=None, bevel=0):
        """Any shape that `build` puts into an empty bmesh. mat: steel, rubber, pad, frame, cable or accent.
        parent: the empty it moves with, None for what stands still."""
        bm = bmesh.new()
        build(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        self.sc.collection.objects.link(o)
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL')
            b.width, b.segments, b.limit_method, b.angle_limit = bevel, 2, 'ANGLE', rad(35)
            b.harden_normals = False
        for q in me.polygons:
            q.use_smooth = True
        o.modifiers.new('Normals', 'WEIGHTED_NORMAL').keep_sharp = True
        if parent:
            o.parent = parent
        self.gear.append((o, mat))
        return o

    def rod(self, name, a, b, r, mat, parent=None, seg=20, bevel=0, r2=None):
        """A round bar of radius r from a to b."""
        a, b = Vector(a), Vector(b)
        m = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return self.part(name, mat, parent, lambda bm: bmesh.ops.create_cone(
            bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, matrix=m), bevel)

    def box(self, name, size, at, mat, tilt=0, parent=None, bevel=.01):
        """A block with rounded edges, tipped by `tilt` round the X axis."""
        m = Matrix.Translation(at) @ Matrix.Rotation(rad(tilt), 4, 'X') @ Matrix.Diagonal((*size, 1))
        return self.part(name, mat, parent, lambda bm: bmesh.ops.create_cube(bm, size=1, matrix=m), bevel)

    def empty(self, name):
        """A root for equipment that moves: set `self.moving[name].matrix_world` in the pose."""
        o = bpy.data.objects.new(name, None)
        self.sc.collection.objects.link(o)
        self.moving[name] = o
        return o

    def rubber_disc(self, name, x0, x1, r, parent, hub=True):
        """A plate or dumbbell head around the X axis with a raised rim and a steel hub."""
        prof = [(x0, .02), (x0, r * .55), (x0 + (x1 - x0) * .12, r * .60), (x0 + (x1 - x0) * .12, r * .80), (x0, r * .85), (x0, r * .96),
                (x0 + (x1 - x0) * .12, r), (x1 - (x1 - x0) * .12, r), (x1, r * .96), (x1, r * .85), (x1 - (x1 - x0) * .12, r * .80), (x1 - (x1 - x0) * .12, r * .60), (x1, r * .55), (x1, .02)]

        def build(bm):
            n = 36
            rows = [[bm.verts.new((x, q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n))) for i in range(n)] for x, q in prof]
            for a, b in zip(rows, rows[1:]):
                for i in range(n):
                    bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1])
        o = self.part(name, 'rubber', parent, build, .002)
        if hub:
            self.rod(name + ' hub', (x0 - .001 if x0 < x1 else x0 + .001, 0, 0), (x1 + .001 if x0 < x1 else x1 - .001, 0, 0), r * .2, 'steel', parent, bevel=.002)
        return o

    # --- bars, dumbbells, benches -------------------------------------------------------------------

    BENCH = 30                      # degrees the back of a bench stands up; 30 is for the upper chest

    def barbell(self, big=.225, small=.150):
        """An Olympic bar with one or two plates a side, centred on the empty `bar`."""
        bar = self.empty('bar')
        self.rod('Bar', (-.655, 0, 0), (.655, 0, 0), .0142, 'steel', bar)
        for sx in (-1, 1):
            self.rod(f'Sleeve {sx}', (sx * .655, 0, 0), (sx * 1.07, 0, 0), .025, 'steel', bar, bevel=.002)
            self.rod(f'Collar {sx}', (sx * .640, 0, 0), (sx * .668, 0, 0), .037, 'steel', bar, bevel=.004)
            self.rubber_disc(f'Plate {sx}', sx * .670, sx * .735, big, bar)
            if small:
                self.rubber_disc(f'Small plate {sx}', sx * .738, sx * .768, small, bar)
            clip = .771 if small else .738
            self.rod(f'Clip {sx}', (sx * clip, 0, 0), (sx * (clip + .029), 0, 0), .036, 'accent', bar, bevel=.004)
        return bar

    def dumbbell(self, s, k=1.0):
        """A round dumbbell along the X axis, centred on the empty `bell_<side>`. k scales it."""
        root = self.empty('bell_' + s)
        self.rod('Handle ' + s, (-.07, 0, 0), (.07, 0, 0), .0155, 'steel', root)
        for sx in (-1, 1):
            self.rod(f'Neck {s}{sx}', (sx * .062, 0, 0), (sx * .078, 0, 0), .027, 'steel', root, bevel=.003)
            end = .076 + .082 * k
            self.rubber_disc(f'Head {s}{sx}', sx * .076, sx * end, .072 * k, root, hub=False)
            self.rod(f'Cap {s}{sx}', (sx * (end - .008), 0, 0), (sx * (end + .0025), 0, 0), .036 * k, 'accent', root, bevel=.003)
        return root

    # --- posture ------------------------------------------------------------------------------------

    def torso(self):
        """Skin points without arms and hands, posed."""
        co = positions(self.body)
        if not hasattr(self, '_no_arms'):
            arm = {g.index for g in self.body.vertex_groups if g.name.split('_')[0] in
                   ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')}
            self._no_arms = np.array([sum(g.weight for g in v.groups if g.group in arm) < .3 for v in self.body.data.vertices])
        return co[self._no_arms[:len(co)]]

    def legs(self, shin, thigh, half, toe):
        """Bend the legs: shin forward and thigh backward from vertical, in degrees. Returns the hip point."""
        b = self.rig.data.bones
        k = math.cos(rad(toe))
        side = half - b['thigh_l'].head_local.x
        a, c = b['calf_l'].length, b['thigh_l'].length
        y = (-a * math.sin(rad(shin)) + c * math.sin(rad(thigh))) * k
        z = a * math.cos(rad(shin)) + c * math.cos(rad(thigh))
        z = min(z, math.sqrt(((a + c) * .9965) ** 2 - side * side - y * y))
        return Vector((0, y, z + b['foot_l'].head_local.z))

    def reach(self, s, straight=.996):
        """How far below the shoulder a hanging bar sits, along the arm."""
        c, _, kn = self.grip[s]
        return (self.pb(f'upperarm_{s}').bone.length + self.pb(f'lowerarm_{s}').bone.length) * straight + c.dot(kn)

    def shrug(self, up=0.0, back=0.0, lean=0.0):
        """Shoulder blades: `up` lifts them, `back` brings them together (degrees), on a trunk leaning `lean`."""
        t = Matrix.Rotation(rad(lean), 3, 'X')
        for s, sx in (('l', 1), ('r', -1)):
            self.turn(f'clavicle_{s}', t @ Y, -sx * up)
            self.turn(f'clavicle_{s}', t @ Z, sx * back)

    def arm(self, s, d, e, axis, bell=True):
        """Upper arm along d, forearm along e, the hand straight on, closed around a handle along axis."""
        d, e, axis = (Vector(v).normalized() for v in (d, e, axis))
        axis = (axis - e * axis.dot(e)).normalized()
        sh = self.head(f'upperarm_{s}')
        elbow = sh + d * self.pb(f'upperarm_{s}').bone.length
        wrist = elbow + e * self.pb(f'lowerarm_{s}').bone.length
        c, ax, kn = self.grip[s]
        at = wrist + (frame3(axis, e) @ frame3(ax, kn).transposed()) @ c
        self.hold(s, at, axis, e, elbow - (sh + wrist) / 2)
        if bell:
            m = axis.to_track_quat('X', 'Z').to_matrix().to_4x4()
            m.translation = at
            self.moving['bell_' + s].matrix_world = m
        return at

    def under(self, s, at, up):
        """Elbow direction that brings the forearm as close to vertical as the bar at `at` allows."""
        c, _, kn = self.grip[s]
        wrist = Vector(at) - Vector(up).normalized() * c.dot(kn)
        sh = self.head(f'upperarm_{s}')
        a, b = self.pb(f'upperarm_{s}').bone.length, self.pb(f'lowerarm_{s}').bone.length
        v = wrist - sh
        d = min(v.length, (a + b) * .9985)
        v.normalize()
        x = (a * a - b * b + d * d) / (2 * d)
        h = math.sqrt(max(a * a - x * x, 1e-8))
        e1 = v.orthogonal().normalized()
        e2 = v.cross(e1)
        ring = [e1 * math.cos(q) + e2 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 720, endpoint=False)]
        below = [q for q in ring if (sh + v * x + q * h).z < wrist.z]
        return min(below, key=lambda q: (sh + v * x + q * h - wrist).xy.length)

    def _bench_body(self):
        """Lie on a flat bench, feet on the floor."""
        self.reset()
        self.trunk((0, 0, self.seat), -91.3)                      # the shoulder blades carry the load
        low, chest, neck, head = self.fit['lie']
        self.turn('spine_01', X, low)
        self.turn('spine_03', X, chest)
        self.turn('neck_01', X, neck)
        self.turn('head', X, head)
        self.feet((.25, -.40), 16, .55)
        self.shrug(back=10, lean=-90)

    def _stand(self, lean=0.0):
        """Stand with the feet hip-width apart."""
        self.reset()
        self.trunk(self.legs(4, -2, .140, 10), lean)
        self.feet((.140, 0), 10)

    def leg(self, s, ankle, pole, turn=0.0, toe=0.0):
        """One leg: ankle joint at `ankle`, knee toward `pole`, the foot tipped by `turn` degrees (90 points the toes down)."""
        sx = 1 if s == 'l' else -1
        self.limb(f'thigh_{s}', f'calf_{s}', ankle, pole)
        f = self.pb(f'foot_{s}')
        m = (Matrix.Rotation(rad(sx * toe), 3, 'Z') @ Matrix.Rotation(rad(turn), 3, 'X') @ f.bone.matrix_local.to_3x3()).to_4x4()
        m.translation = f.head
        f.matrix = m
        self.pb(f'ball_{s}').matrix_basis.identity()
        update()

    def bend_toes(self, s, turn):
        """The toes stay where a foot tipped by `turn` degrees would stand flat, and the shoe bends at the ball of the foot."""
        f = self.pb(f'ball_{s}')
        m = (Matrix.Rotation(rad(turn), 3, 'X') @ self.pb(f'foot_{s}').matrix.to_3x3() @ self.pb(f'foot_{s}').bone.matrix_local.to_3x3().inverted() @ f.bone.matrix_local.to_3x3()).to_4x4()
        m.translation = f.head
        f.matrix = m
        update()

    def plant(self, s, wrist, forward, pole):
        """A flat hand on a surface: wrist joint at `wrist`, fingers along `forward`, palm down."""
        sx = 1 if s == 'l' else -1
        _, ax, kn = self.grip[s]
        for n in self.fist:
            if n.endswith('_' + s):
                self.pb(n).matrix_basis.identity()
        self.limb(f'upperarm_{s}', f'lowerarm_{s}', wrist, pole)
        ha = self.pb(f'hand_{s}')
        m = (frame3(X * -sx, Vector(forward)) @ frame3(ax, kn).transposed()).to_4x4()
        m.translation = ha.head
        ha.matrix = m
        update()

    def flat_bench(self, x, y0, y1, top, wide=.29):
        """A flat bench along the Y axis from y0 to y1."""
        mid, long = (y0 + y1) / 2, y1 - y0
        self.box('Bench pad', (wide, long, .075), (x, mid, top - .0375), 'pad', bevel=.026)
        self.box('Rail', (.06, long - .16, .05), (x, mid, top - .10), 'frame', bevel=.008)
        for i, y in enumerate((y0 + .16, y1 - .16)):
            self.box(f'Post {i}', (.06, .06, top - .10), (x, y, (top - .10) / 2), 'frame', bevel=.008)
            self.box(f'Foot {i}', (.42, .07, .05), (x, y, .025), 'frame', bevel=.01)

    def shoulders_to(self, goal, body):
        """Hang the body from its shoulders: `body(hip)` poses it, the shoulder joints end at `goal`."""
        hip = Vector((0, 0, 1))
        body(hip)
        sh = self.head('upperarm_l')
        body(hip + Vector((0, goal.y - sh.y, goal.z - sh.z)))

    # --- weight stack -------------------------------------------------------------------------------

    def tower(self, k, x, y, face, t):
        """Weight stack k at (x, y), t tall, turned by `face` degrees from +Y. Its upper weights ride on `stack_<k>`."""
        place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(face), 4, 'Z')
        first = len(self.gear)
        for sx in (-1, 1):
            self.box(f'Upright {k}{sx}', (.05, .07, t), (sx * .185, 0, t / 2), 'frame', bevel=.008)
            self.box(f'Skid {k}{sx}', (.07, .56, .05), (sx * .185, .04, .025), 'frame', bevel=.01)
            self.rod(f'Guide {k}{sx}', (sx * .085, -.01, .06), (sx * .085, -.01, t - .03), .009, 'steel', seg=12)
        self.box(f'Head {k}', (.42, .08, .07), (0, 0, t), 'frame', bevel=.01)
        self.box(f'Sill {k}', (.32, .07, .05), (0, 0, .025), 'frame', bevel=.01)
        self.rod(f'Lift {k}', (0, -.01, .60), (0, -.01, t), .0042, 'cable', seg=10)
        for i in range(6):
            self.box(f'Weight {k}{i}', (.29, .10, .036), (0, -.01, .08 + .040 * i), 'rubber', bevel=.004)
        stack = self.empty(f'stack_{k}')
        for i in range(6, 11):
            self.box(f'Weight {k}{i}', (.29, .10, .036), (0, -.01, .08 + .040 * i), 'rubber', parent=stack, bevel=.004)
        self.rod(f'Stem {k}', (0, -.01, .50), (0, -.01, .60), .012, 'steel', stack, seg=12)
        self.box(f'Pin {k}', (.012, .05, .012), (0, .065, .08 + .040 * 6), 'accent', parent=stack, bevel=.003)
        self.towers = {**getattr(self, 'towers', {}), k: place}
        self._put(first, place)
        return place

    def _put(self, first, place):
        """Move everything built since gear number `first` that stands still."""
        for o, _ in self.gear[first:]:
            if not o.parent:
                o.matrix_world = place

    def lift(self, k, up):
        """Raise the upper weights of stack k by `up` metres."""
        self.moving[f'stack_{k}'].matrix_world = self.towers[k] @ Matrix.Translation((0, 0, up))
