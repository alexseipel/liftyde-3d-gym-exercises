# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with dumbbells."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, frame3, positions, rad, soft, update

EXERCISES = {
    'incline': dict(id='dumbbell-incline-bench-press', name='Incline bench press', equipment='Dumbbells', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=48, el=16, at=(0, -.02, .735), dist=8.2, lens=94),
    'dbbench': dict(id='dumbbell-bench-press', name='Bench press', equipment='Dumbbells', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=46, el=19, at=(0, .06, .60), dist=8.6, lens=94),
    'dbpress': dict(id='dumbbell-shoulder-press', name='Shoulder press', equipment='Dumbbells', working=['front delts'], helping=['side delts', 'triceps'],
        beats=UP_FIRST, az=26, el=15, at=(0, -.10, .85), dist=9.4, lens=94),
    'lateral': dict(id='dumbbell-lateral-raise', name='Lateral raise', equipment='Dumbbells', working=['side delts'], helping=[],
        beats=UP_FIRST, az=26, el=7, at=(0, -.05, .92), dist=8.6, lens=95),
    'curl': dict(id='dumbbell-curl', name='Biceps curl', equipment='Dumbbells', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=36, el=7, at=(0, -.05, .92), dist=8.4, lens=95),
    'hammer': dict(id='dumbbell-hammer-curl', name='Hammer curl', equipment='Dumbbells', working=['biceps', 'forearms'], helping=[],
        beats=UP_FIRST, az=48, el=7, at=(0, -.05, .92), dist=8.4, lens=95),
    'split': dict(id='dumbbell-bulgarian-split-squat', name='Bulgarian split squat', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=62, el=9, at=(0, .22, .80), dist=8.8, lens=95),
    'lunge': dict(id='dumbbell-lunge', name='Lunge', equipment='Dumbbells', working=['quads'], helping=['glutes'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, -.36, .84), dist=9.0, lens=95),
    'dbrow': dict(id='dumbbell-row', name='One-arm row', equipment='Dumbbell', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=122, el=20, at=(0, -.12, .62), dist=8.2, lens=95),
}


class Dumbbells:
    # --- incline bench press ------------------------------------------------------------------------

    def build_incline(self):
        for s in 'lr':
            self.dumbbell(s)
        self._incline_bench()

    def _incline_bench(self):
        self.seat = .56
        self._incline_body()
        co = positions(self.body)
        g = rad(self.BENCH)
        u, n = Vector((0, math.cos(g), math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))
        lying = (abs(co[:, 0]) < .13) & (co[:, 2] > self.seat + .08)
        gap = min(float(v) for v in (co[lying] @ n))              # the back rests on the pad
        top = n * (gap + .006)
        hip = Vector((0, 0, self.seat))
        along = hip.dot(u)
        thick = .075
        self.box('Back pad', (.29, .84, thick), top - n * thick / 2 + u * (along + .43), 'pad', self.BENCH, bevel=.026)
        butt = (abs(co[:, 0]) < .2) & (abs(co[:, 1]) < .12)
        sz = float(co[butt, 2].min()) + .012
        self.seat_top = sz
        self.box('Seat pad', (.29, .33, .075), (0, -.17, sz - .035), 'pad', -6, bevel=.026)
        spine = top - n * (thick + .03)
        a, b = spine + u * (along + .08), spine + u * (along + .74)
        self.box('Back rail', (.06, .70, .05), (a + b) / 2, 'frame', self.BENCH, bevel=.008)
        fy = (-.24, .72)
        self.box('Foot front', (.40, .07, .05), (0, fy[0], .025), 'frame', bevel=.01)
        self.box('Foot rear', (.58, .07, .05), (0, fy[1], .025), 'frame', bevel=.01)
        self.box('Rail', (.07, fy[1] - fy[0], .06), (0, sum(fy) / 2, .075), 'frame', bevel=.01)
        self.rod('Post front', (0, -.16, .08), (0, -.14, sz - .07), .032, 'frame', bevel=.004)
        self.rod('Strut', (0, .52, .09), b - u * .10, .026, 'steel', bevel=.003)
        for sx in (-1, 1):
            self.rod(f'Wheel {sx}', (sx * .26, fy[1] + .02, .045), (sx * .30, fy[1] + .02, .045), .045, 'rubber', bevel=.006)

    def _incline_body(self):
        self.reset()
        self.trunk((0, 0, self.seat), -(90 - self.BENCH))
        low, chest, neck, head = self.fit['lie']
        self.turn('spine_01', X, low)
        self.turn('spine_03', X, chest)                           # chest up
        self.turn('neck_01', X, neck)
        self.turn('head', X, head)
        self.feet((.25, -.47), 14, .55)
        for s, sx in (('l', 1), ('r', -1)):                       # lie on the shoulder blades, not through them
            self.turn(f'clavicle_{s}', Matrix.Rotation(rad(-(90 - self.BENCH)), 3, 'X') @ Z, sx * 10)

    def pose_incline(self, p):
        self._incline_body()
        self._press_bells(p)

    def _press_bells(self, p):
        t = Matrix.Rotation(rad(-(90 - self.BENCH)), 3, 'X')
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            la, lf = self.pb(f'upperarm_{s}').bone.length, self.pb(f'lowerarm_{s}').bone.length
            # Upper arm: from straight up to about 50 degrees out from the ribs, elbow just below the chest line.
            low = t @ Vector((sx * math.sin(rad(self.fit['press'][0])), self.fit['press'][1], -math.cos(rad(self.fit['press'][0]))))
            high = Vector((sx * .10, -.06, 1)).normalized()
            q = high.rotation_difference(low.normalized())
            d = Matrix.Rotation(q.angle * p, 3, q.axis) @ high
            elbow = sh + d * la
            wrist = elbow + Vector((-sx * (.14 - .06 * p), .02, 1)).normalized() * lf
            turn = 8 + 22 * p                                      # the palms turn in a little as the elbows come down
            axis = Vector((-sx * math.cos(rad(turn)), math.sin(rad(turn)), 0))
            up = Vector((-sx * .03, .03, 1))
            c, ax, kn = self.grip[s]
            at = wrist + (frame3(up, axis) @ frame3(kn, ax).transposed()) @ c
            self.hold(s, at, axis, up, d)
            m = Matrix.Rotation(math.atan2(axis.y, axis.x), 4, 'Z')
            m.translation = at
            self.moving['bell_' + s].matrix_world = m
        update()

    # --- lateral raise ------------------------------------------------------------------------------

    def build_lateral(self):
        for s in 'lr':
            self.dumbbell(s, .80)

    def pose_lateral(self, p):
        self._stand(4)
        self.turn('head', X, -3)
        self.shrug(up=17 * soft(p * 1.1 - .1))                      # the shoulder blade joins in after the first third
        a, plane, bend = rad(11 + 77 * p), rad(18), rad(14)
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a) * math.cos(plane), -math.sin(a) * math.sin(plane), -math.cos(a)))
            fwd = (-Y + d * d.y).normalized()
            self.arm(s, d, d * math.cos(bend) + fwd * math.sin(bend), -Y)      # thumbs point forward
        update()

    # --- dumbbell biceps curl -----------------------------------------------------------------------

    def build_curl(self):
        for s in 'lr':
            self.dumbbell(s, .80)

    def pose_curl(self, p):
        self._stand(1)
        self.shrug(back=5)
        flex = rad(20 + 122 * p)                                    # of the forearm, from hanging straight down
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * .13, -.13, -1))                        # the upper arm stays where it is
            out = .20 - .10 * p
            e = Vector((sx * out, -math.sin(flex), -math.cos(flex)))
            self.arm(s, d, e, Vector((sx, .10 * (1 - p), 0)))       # palms face forward, then the shoulder
        update()

    # --- dumbbell bench press and seated shoulder press ---------------------------------------------

    def build_dbbench(self):
        self.BENCH, self.seat = 0, .550
        for s in 'lr':
            self.dumbbell(s)
        self._bench_body()
        co = self.torso()
        self.pad_top = float(co[(abs(co[:, 0]) < .13) & (co[:, 1] > -.10), 2].min()) + .006
        self.flat_bench(0, -.20, self.head('head').y + .24, self.pad_top)

    def pose_dbbench(self, p):
        self._bench_body()
        self._press_bells(p)

    def build_dbpress(self):
        self.BENCH = 80
        self.build_incline()

    def pose_dbpress(self, p):
        self._incline_body()
        self.shrug(up=16 * p, lean=self.BENCH - 90)
        for s, sx in (('l', 1), ('r', -1)):
            low = Vector((sx * .84, -.40, -.48)).normalized()       # elbows a little in front, dumbbells at shoulder height
            high = Vector((sx * .19, -.04, 1)).normalized()
            q = low.rotation_difference(high)
            d = Matrix.Rotation(q.angle * p, 3, q.axis) @ low
            e = Vector((-sx * (.02 + .10 * p), .02, 1))
            turn = rad(18 * (1 - p))
            self.arm(s, d, e, Vector((-sx * math.cos(turn), math.sin(turn), 0)))

    # --- hammer curl --------------------------------------------------------------------------------

    def build_hammer(self):
        self.build_curl()

    def pose_hammer(self, p):
        self._stand(1)
        self.shrug(back=5)
        flex = rad(12 + 128 * p)
        for s, sx in (('l', 1), ('r', -1)):
            e = Vector((sx * (.19 - .12 * p), -math.sin(flex), -math.cos(flex)))
            self.arm(s, Vector((sx * .17, -.07, -1)), e, Vector((0, -math.cos(flex), math.sin(flex))))   # thumbs on top

    # --- Bulgarian split squat ----------------------------------------------------------------------

    def build_split(self):
        for s in 'lr':
            self.dumbbell(s, .86)
        self._bench_behind()

    def _bench_behind(self, y=.70, top=.43):
        """A bench across, its middle at y."""
        self.pad_top = top
        self.box('Bench pad', (1.05, .30, .075), (0, y, self.pad_top - .0375), 'pad', bevel=.026)
        self.box('Rail', (.90, .06, .05), (0, y, self.pad_top - .10), 'frame', bevel=.008)
        for sx in (-1, 1):
            self.box(f'Post {sx}', (.06, .06, self.pad_top - .10), (sx * .38, y, (self.pad_top - .10) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.07, .40, .05), (sx * .38, y, .025), 'frame', bevel=.01)

    def pose_split(self, p):
        self._split_body(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * .20, .04, -1)), Vector((sx * .12, -.06, -1)), -Y)

    def _split_body(self, p, shin=(-3, 12)):
        self.reset()
        b = self.rig.data.bones
        shin, thigh = rad(shin[0] + (shin[1] - shin[0]) * p), rad(14 + 71 * p)
        y = -b['calf_l'].length * math.sin(shin) + b['thigh_l'].length * math.sin(thigh)
        z = b['foot_l'].head_local.z + b['calf_l'].length * math.cos(shin) + b['thigh_l'].length * math.cos(thigh)
        lean = 8 + 8 * p
        self.trunk((0, y, z), lean)
        self.turn('neck_01', X, -.3 * lean)
        self.turn('head', X, -.3 * lean)
        self.leg('l', Vector((.115, 0, b['foot_l'].head_local.z)), Vector((.03, -1, 0)), 0, 4)
        self.leg('r', Vector((-.115, .600, self.pad_top + .054)), Vector((-.02, -1, -.9)), 158)

    # --- one-arm dumbbell row -----------------------------------------------------------------------

    def build_dbrow(self):
        self.dumbbell('l', 1.0)
        self.pad_top = .44
        self.flat_bench(-.13, -.72, .52, self.pad_top)

    def pose_dbrow(self, p):
        self.reset()
        b = self.rig.data.bones
        lean = 81
        knee = Vector((-.13, -.02, self.pad_top + .058))
        hip = Vector((-.02, knee.y + b['thigh_r'].length * .10, knee.z + b['thigh_r'].length * .985))
        self.trunk(hip, lean)
        self.turn('neck_01', X, -10)
        self.turn('head', X, -12)
        self.leg('r', knee + Vector((0, b['calf_r'].length * .995, .012)), Vector((0, -1, -.8)), 172)
        self.leg('l', Vector((.20, .13, b['foot_l'].head_local.z)), Vector((.15, -1, 0)), 0, 8)
        t = Matrix.Rotation(rad(lean), 3, 'X')
        self.turn('clavicle_l', t @ Z, -8 + 24 * soft(p))           # the shoulder blade starts the pull
        sh = self.head('upperarm_r')
        self.plant('r', Vector((-.15, sh.y - .02, self.pad_top + .028)), -Y, Vector((-.6, .8, 0)))
        low, high = Vector((.03, -.03, -1)).normalized(), Vector((.42, .95, .24)).normalized()
        q = low.rotation_difference(high)
        d = Matrix.Rotation(q.angle * p, 3, q.axis) @ low
        self.arm('l', d, Vector((.02 + .05 * p, -.06 + .10 * p, -1)), -Y)

    # --- lunge --------------------------------------------------------------------------------------

    STRIDE, LUNGE = .88, (-.480, -.085)      # length of the step; at the bottom, the hips from the back foot and above the front knee

    def build_lunge(self):
        for s in 'lr':
            self.dumbbell(s, .86)
        self._shoe_side()

    def _shoe_side(self):
        """The outline of the shoe from the side, from the ankle joint: it decides how high a foot on its toes stands."""
        self.reset()
        self.shoe = np.concatenate([positions(o) for o in self.shoes])[:, 1:] - np.array((self.head('foot_l').y, 0))

    def _on_toes(self, tip):
        """The ankle of a foot that has rolled onto its toes by `tip` degrees, for a foot that stood at y = 0."""
        z0 = self.rig.data.bones['foot_l'].head_local.z
        toe = Vector((0, -.186, .010))
        under = (self.shoe[:, 0] - toe.y) * math.sin(rad(tip)) + (self.shoe[:, 1] - toe.z) * math.cos(rad(tip)) + toe.z
        return toe + Matrix.Rotation(rad(tip), 3, 'X') @ (Vector((0, 0, z0)) - toe) - Z * float(under.min())      # it rolls over the tip of the shoe

    def _staggered(self, front, back, y, z, lean, tip, turn=0.0):
        """Both feet on their lines, the left one ahead: hips at (y, z), or lower where a leg would have to be longer than it is."""
        b = self.rig.data.bones
        far = (b['calf_l'].length + b['thigh_l'].length) * .9965
        side = .125 - b['thigh_l'].head_local.x
        for q in (front, back):
            z = min(z, q.z + math.sqrt(max(far * far - side * side - (y - q.y) ** 2, .01)))
        self.lean = lean
        self.trunk((0, y, z), lean)
        self.turn('head', X, -.6 * lean)
        self.leg('l', front + X * .125, Vector((.04, -1, 0)), turn, 4)
        self.leg('r', back - X * .125, Vector((-.03, -1, -.25)), tip, 2)

    def _lunge_body(self, p):
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        go, sink = soft(p / .46), soft((p - .12) / .88)
        front = Vector((0, -self.STRIDE * go, z0 + .075 * math.sin(math.pi * go) ** 1.2))
        tip = 60 * soft((p - .10) / .75)                            # the back heel comes up, the toes stay
        high, low = z0 + (a + c) * .9965, z0 + a * .995 + c * self.LUNGE[1]
        self._staggered(front, self._on_toes(tip), self.LUNGE[0] * soft((p - .10) / .90), high + (low - high) * sink, 2 + 6 * sink, tip, -14 * math.sin(math.pi * go))

    def pose_lunge(self, p):
        self._lunge_body(p)
        self._bells_down(.05 * soft(p / .25))                       # past the thigh that swings forward

    def _bells_down(self, wide=0.0):
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * (.20 + wide), .03, -1)), Vector((sx * (.12 + wide), -.07, -1)), -Y)
