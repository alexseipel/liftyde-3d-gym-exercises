# SPDX-License-Identifier: GPL-3.0-or-later
"""What exercises of several modules use: the wrist bench, the weight belt, a plate on the chest, a seat with a back."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import X, Y, Z, frame3, rad, soft

class Common:
    def _raise_one(self, p):
        """The body for one arm: upright, the other hand on its hold."""
        self._stand(4)
        self.turn('head', X, -3)
        up = 17 * soft(p * 1.1 - .1)
        self.turn('clavicle_l', Y, -up)
        self.hold('r', self.stay, Z, Vector((-.55, -.80, .10)), Vector((-.75, .35, -1)), .8)

    def _wrist_body(self, lean):
        self.reset()
        self.trunk((0, 0, .53), lean)
        self.turn('neck_01', X, -.12 * lean)
        self.turn('head', X, -.30 * lean)
        self.feet((.150, -.40), 6)

    def _thigh_top(self, s, y):
        """Height of the thigh's upper side at y."""
        x = self.head('calf_' + s).x
        co = self.torso()
        return float(co[(abs(co[:, 0] - x) < .035) & (abs(co[:, 1] - y) < .02) & (co[:, 2] < .75), 2].max())

    def _build_wrist(self):
        self._wrist_body(2)
        co = self.torso()
        on = (abs(co[:, 0]) < .15) & (co[:, 1] > -.12) & (co[:, 1] < .2)
        self.seat_top = float(co[on, 2].min()) + .012
        self.flat_bench(0, -.16, .92, self.seat_top)
        knee = self.head('calf_l')
        y = knee.y - .055
        self.wrist_at = Vector((knee.x, y, self._thigh_top('l', y + .070) + .034))
        fore = self.pb('lowerarm_l').bone.length
        lo, hi = 10.0, 75.0
        for _ in range(12):                                         # lean until the forearm lies on the thigh
            mid = (lo + hi) / 2
            self._wrist_body(mid)
            self.limb('upperarm_l', 'lowerarm_l', self.wrist_at, Vector((.10, .8, -1)))
            e = self.head('lowerarm_l')
            lo, hi = (mid, hi) if e.z > self._thigh_top('l', min(e.y, self.wrist_at.y + fore)) + .042 else (lo, mid)
        self.wrist_lean = lo

    def _wrist_hand(self, s, palm_up, deg):
        """The hand turns in the wrist, `deg` degrees up from the line of the forearm. Returns where the handle is."""
        sx = 1 if s == 'l' else -1
        w = Vector((sx * self.wrist_at.x, *self.wrist_at.yz))
        self.limb(f'upperarm_{s}', f'lowerarm_{s}', w, Vector((sx * .10, .8, -1)))
        f = (self.pb(f'lowerarm_{s}').tail - self.pb(f'lowerarm_{s}').head).normalized()
        up = Matrix.Rotation(rad(-deg), 3, 'X') @ Vector((0, f.y, f.z)).normalized()
        axis = X * (sx if palm_up else -sx)
        c, ax, kn = self.grip[s]
        at = w + (frame3(axis, up) @ frame3(ax, kn).transposed()) @ c
        self.hold(s, at, axis, up, Vector((sx * .10, .8, -1)))
        return at

    def _row_stance(self, lean, hip, front, back, p):
        """Right foot ahead, left foot behind, trunk bent over: for rows with the left arm."""
        self.reset()
        self.trunk(hip, lean)
        self.turn('neck_01', X, -.15 * lean)
        self.turn('head', X, -.17 * lean)
        z = self.rig.data.bones['foot_l'].head_local.z
        self.leg('r', Vector((-.125, front, z)), Vector((-.10, -1, 0)), 0, 6)
        self.leg('l', Vector((.130, back, z + .052)), Vector((.10, -1, 0)), 20, 12)
        t = Matrix.Rotation(rad(lean), 3, 'X')
        self.turn('clavicle_l', t @ Z, -8 + 24 * soft(p))           # the shoulder blade starts the pull

    def _chest_plate(self, z, r):
        """A plate that lies flat on the chest, its middle at the height z of the standing figure."""
        co = np.array([v.co for v in self.body.data.vertices])
        near = co[(np.hypot(co[:, 0], co[:, 2] - z) < r) & (abs(co[:, 0]) < .15)]
        self.plate_at = Vector((0, float(near[:, 1].min()) - .022, z))
        self.rubber_disc('Plate', -.022, .022, r, self.empty('plate'))

    def _hands_on_plate(self):
        """Both palms press the plate against the chest, side by side."""
        chest = self.on_chest()
        r = chest.to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            at = chest @ (self.plate_at + Vector((sx * .062, -.024, -.012)))
            self.cup(s, at, r @ Y, r @ Vector((-sx * .62, 0, .78)), r @ Vector((sx * 1, -.30, -.75)))

    def _plate_on_chest(self):
        self.moving['plate'].matrix_world = self.on_chest() @ Matrix.Translation(self.plate_at) @ Matrix.Rotation(rad(90), 4, 'Z')

    BELT_Z, CHAIN = .075, .50       # the belt's middle above the hip joints, length of the chain on each side

    def _belt_ring(self):
        """A belt that lies on the hips, with a ring on both sides in front."""
        self.reset()
        co = self.torso()
        n, z = 48, self.hip0.z + self.BELT_Z
        angle = np.arctan2(co[:, 1], co[:, 0])
        rows = []
        for dz in (-.038, .038):
            near = co[abs(co[:, 2] - z - dz) < .020]
            a = angle[abs(co[:, 2] - z - dz) < .020]
            turn = np.linspace(-math.pi, math.pi, n, endpoint=False)
            r = np.array([np.hypot(*near[abs((a - q + math.pi) % (2 * math.pi) - math.pi) < .14].T[:2]).max() for q in turn])
            r = sum(np.roll(r, i) * w for i, w in ((-1, .25), (0, .5), (1, .25)))       # leather does not follow every dent
            for off in (.010, .001):
                rows.append([Vector((math.cos(q) * (v + off), math.sin(q) * (v + off), z + dz)) for q, v in zip(turn, r)])
        rows = [rows[0], rows[2], rows[3], rows[1]]                 # outside up, inside down

        def build(bm):
            verts = [[bm.verts.new(v) for v in row] for row in rows]
            for a, b in zip(verts, verts[1:] + verts[:1]):
                for i in range(n):
                    bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        belt = self.empty('belt')
        self.part('Belt', 'rubber', belt, build)
        front = [v for v in rows[0] if v.y < 0]
        self.rings = []
        for sx in (-1, 1):
            v = min(front, key=lambda q: abs(q.x - sx * .095))
            at = Vector((v.x, v.y - .006, z))
            self.rod(f'Belt ring {sx}', at - Z * .022, at + Z * .022, .0085, 'steel', belt, bevel=.003)
            self.rings.append(at)

    def _knee_fall(self, lean, knee, half=.110, foot=140):
        """Straight from the knees to the head, tipped forward by `lean` degrees. The lower legs lie level behind."""
        self.reset()
        b = self.rig.data.bones
        a = rad(lean)
        self.trunk(knee + Vector((0, -math.sin(a), math.cos(a))) * b['thigh_l'].length * .999, lean)
        self.turn('neck_01', X, -.06 * lean)
        self.turn('head', X, -.10 * lean)
        for s, sx in (('l', 1), ('r', -1)):
            ankle = Vector((sx * half, knee.y + b['calf_l'].length * .9985, knee.z))
            self.leg(s, ankle, Vector((0, -1, -.35)), foot, 3)

    def _step(self):
        self.STEP = .10
        self.box('Step', (.58, .30, .040), (0, -.112, self.STEP - .020), 'rubber', bevel=.010)
        self.box('Step box', (.52, .24, self.STEP - .038), (0, -.118, (self.STEP - .038) / 2), 'frame', bevel=.008)

    def build_bodycalf(self):
        self._step()
        y, z = -.44, 1.16
        self.rod('Rail', (-.46, y, z), (.46, y, z), .0190, 'steel', bevel=.003)
        for sx in (-1, 1):
            self.rod(f'Rail post {sx}', (sx * .44, y, .02), (sx * .44, y, z), .0190, 'frame', bevel=.003)
            self.ball(f'Rail corner {sx}', (sx * .46, y, z), .0195, 'steel')
            self.box(f'Rail foot {sx}', (.07, .46, .04), (sx * .44, y, .020), 'frame', bevel=.008)
        self.rail = Vector((.215, y, z))

    SPLIT = .84                     # from the front foot to the back one: both knees are square at the bottom

    def _split_stance(self, p):
        """Feet stay where they are, the hips go straight down and up: front and back ankle, hips along and up, how far the back foot tips."""
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        tip = 38 + 22 * p
        back = self._on_toes(tip) + Y * self.SPLIT
        y = self.SPLIT + self.LUNGE[0]
        far = (a + c) * .992
        high = min(q.z + math.sqrt(far * far - (y - q.y) ** 2) for q in (Vector((0, 0, z0)), back))
        low = z0 + a * .995 + c * self.LUNGE[1]
        return Vector((0, 0, z0)), back, y, high + (low - high) * p, tip

    def _seat_body(self, nod=0.0):
        self._incline_body()
        self.turn('neck_01', X, -nod * .4)
        self.turn('head', X, -nod * .6)

    def _seat_front(self, z):
        """The front of the body at height z, from the nose down to the chest."""
        self._seat_body()
        co = self.torso()
        return float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - z) < .02), 1].min())

    def _seat_top(self, y):
        """How high the bar goes with nearly straight elbows."""
        z = self.head('upperarm_l').z
        lo, hi = z + .3, z + .75
        for _ in range(12):
            mid = (lo + hi) / 2
            self._seat_body()
            self.shrug(up=20, lean=self.BENCH - 90)
            self._press_hand('l', 1, Vector((0, y, mid)), 1)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            lo, hi = (mid, hi) if math.degrees((u.tail - u.head).angle(l.tail - l.head)) > 8 else (lo, mid)
        return lo

    def _arm_out(self, s):
        """The free arm hangs a little away from the body, for balance."""
        sx = 1 if s == 'l' else -1
        self.arm(s, Vector((sx * .34, -.02, -1)), Vector((sx * .22, -.20, -1)), Vector((-sx * .25, -1, 0)), False)

    def bend(self, s, low, high, p):
        """Upper arm direction on the shortest way from low to high."""
        low, high = Vector(low).normalized(), Vector(high).normalized()
        q = low.rotation_difference(high)
        return Matrix.Rotation(q.angle * p, 3, q.axis) @ low

    SHRUG_GRIP = .290

    def _shrug_body(self, p):
        """Returns how high the bar hangs."""
        self._stand(2)
        self.shrug(up=-5 + 31 * p, back=3)
        sh, r = self.head('upperarm_l'), self.reach('l')
        return sh.z - math.sqrt(r * r - (self.shrug_y - sh.y) ** 2 - (self.SHRUG_GRIP - sh.x) ** 2)

    def pose_barshrug(self, p):
        at = Vector((0, self.shrug_y, self._shrug_body(p)))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._hang(s, sx, at, self.SHRUG_GRIP, Vector((sx * .5, 1, .1)))
