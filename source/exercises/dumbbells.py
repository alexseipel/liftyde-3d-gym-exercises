# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with dumbbells."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, flow, frame3, lowest_of, positions, rad, soft, swing, update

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
    'dbfly': dict(id='dumbbell-fly', name='Fly', equipment='Dumbbells', working=['chest'], helping=['front delts'],
        beats=DOWN_FIRST, az=40, el=20, at=(0, .06, .62), dist=9.0, lens=94),
    'pullover': dict(id='dumbbell-pullover', name='Pullover', equipment='Dumbbell', working=['chest'], helping=['lats', 'triceps'],
        beats=DOWN_FIRST, az=56, el=15, at=(0, .2, .62), dist=9.4, lens=92),
    'dbstandpress': dict(id='dumbbell-overhead-press', name='Overhead press', equipment='Dumbbells', working=['front delts'], helping=['side delts', 'triceps'],
        beats=UP_FIRST, az=36, el=7, at=(0, -.05, 1.14), dist=10.8, lens=90),
    'arnold': dict(id='dumbbell-arnold-press', name='Arnold press', equipment='Dumbbells', working=['front delts'], helping=['side delts', 'triceps'],
        beats=UP_FIRST, az=26, el=15, at=(0, -.1, .85), dist=9.4, lens=94),
    'frontraise': dict(id='dumbbell-front-raise', name='Front raise', equipment='Dumbbells', working=['front delts'], helping=[],
        beats=UP_FIRST, az=48, el=7, at=(0, -.12, .92), dist=8.6, lens=95),
    'reversefly': dict(id='dumbbell-reverse-fly', name='Reverse fly', equipment='Dumbbells', working=['rear delts'], helping=['upper back'],
        beats=UP_FIRST, az=142, el=20, at=(0, -.12, .72), dist=8.8, lens=95),
    'shrugs': dict(id='dumbbell-shrug', name='Shrug', equipment='Dumbbells', working=['traps'], helping=[],
        beats=UP_FIRST, az=146, el=9, at=(0, -.02, .92), dist=8.4, lens=95),
    'inclinecurl': dict(id='dumbbell-incline-curl', name='Incline curl', equipment='Dumbbells', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=52, el=12, at=(0, .06, .7), dist=8.8, lens=92),
    'concentration': dict(id='dumbbell-concentration-curl', name='Concentration curl', equipment='Dumbbell', working=['biceps'], helping=[],
        beats=UP_FIRST, az=24, el=9, at=(.02, -.06, .58), dist=8.0, lens=92),
    'overheaddb': dict(id='dumbbell-overhead-triceps-extension', name='Overhead triceps extension', equipment='Dumbbell', working=['triceps'], helping=[],
        beats=UP_FIRST, az=112, el=10, at=(0, .1, .92), dist=9.6, lens=90),
    'kickback': dict(id='dumbbell-triceps-kickback', name='Triceps kickback', equipment='Dumbbell', working=['triceps'], helping=[],
        beats=UP_FIRST, az=104, el=9, at=(0, -.06, .66), dist=8.8, lens=90),
    'goblet': dict(id='dumbbell-goblet-squat', name='Goblet squat', equipment='Dumbbell', working=['quads'], helping=['glutes'],
        beats=DOWN_FIRST, az=46, el=9, at=(0, -.05, .86), dist=8.2, lens=95),
    'dbrdl': dict(id='dumbbell-romanian-deadlift', name='Romanian deadlift', equipment='Dumbbells', working=['hamstrings', 'glutes'], helping=['lower back'],
        beats=DOWN_FIRST, az=118, el=9, at=(0, -.06, .84), dist=8.4, lens=95),
    'reverselunge': dict(id='dumbbell-reverse-lunge', name='Reverse lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, .3, .84), dist=9.0, lens=95),
    'walkinglunge': dict(id='dumbbell-walking-lunge', name='Walking lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=[(1.65, 1), (.25, 1), (1.65, 0), (.25, 0)], az=66, el=8, at=(0, -.02, .9), dist=10.8, lens=95, keys=33),
    'stepup': dict(id='dumbbell-step-up', name='Step-up', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings'],
        beats=UP_FIRST, az=68, el=8, at=(0, .12, 1.06), dist=11.0, lens=95),
    'carrydb': dict(id='dumbbell-farmers-walk', name="Farmer's walk", equipment='Dumbbells', working=['forearms', 'traps'], helping=['abs', 'obliques', 'glutes'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=52, el=7, at=(0, 0, .9), dist=10.6, lens=95, keys=49),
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

    # --- used by several of the following --------------------------------------------------------------

    def _lane(self, way, front, back, wide=.86, line=.70, gap=.42, rise=None):
        """way: how far the floor passes in one round (m). front, back: where the mat ends. rise: where the lines come up, if not at its front."""
        self.passing = way, front + .11 if rise is None else rise, back - .11, max(round(way / gap), 2)
        self.passing_lines = [f'line_{i}' for i in range(self.passing[3])]          # nobody carries them, and they always come last
        assert self.passing[2] - self.passing[1] < way - .28, 'the lines need some of the round to come back'
        self.box('Mat', (wide, back - front, .016), (0, (front + back) / 2, -.004), 'frame', bevel=.0015)
        for i, name in enumerate(self.passing_lines):
            self.box(f'Line {i}', (line, .026, .003), (0, 0, 0), 'rubber', parent=self.empty(name), bevel=.001)

    def _lane_goes(self, gone):
        """gone: how far the floor has passed in this round (m)."""
        way, front, back, n = self.passing
        for i in range(n):
            s, on = (gone + way * i / n) % way, back - front
            if s < on:
                y, z = front + s, .0055 - .017 * (1 - soft(min(s, on - s) / .03))
            else:
                q = (s - on) / (way - on)
                y, z = back - on * soft(q), -.0115 - .010 * math.sin(math.pi * q)
            self.moving[f'line_{i}'].matrix_world = Matrix.Translation((0, y, z))

    # --- fly -------------------------------------------------------------------------------------------

    def build_dbfly(self):
        self.build_dbbench()

    def pose_dbfly(self, p):
        self._bench_body()
        a, bend = rad(7 + 84 * p), rad(20)                          # the elbow keeps its slight bend all the way
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a), -.16 * p, math.cos(a))).normalized()
            shut = Vector((-sx * math.cos(a), 0, math.sin(a)))
            self.arm(s, d, d * math.cos(bend) + shut * math.sin(bend), Y)

    # --- pullover --------------------------------------------------------------------------------------

    def build_pullover(self):
        self.BENCH, self.seat = 0, .550
        self.dumbbell('l', .95)
        self._bench_body()
        co = self.torso()
        self.pad_top = float(co[(abs(co[:, 0]) < .13) & (co[:, 1] > -.10), 2].min()) + .006
        self.flat_bench(0, -.20, self.head('head').y + .17, self.pad_top)

    def pose_pullover(self, p):
        self._bench_body()
        self.shrug(up=20 * p, lean=-90)
        a, t, mid = rad(-6 + 98 * p), rad(26 - 14 * p), Vector()     # the arms from upright to level, and how far the hands tip
        up, palm = Vector((0, math.cos(t), math.sin(t))), Vector((0, -math.sin(t), math.cos(t)))
        far = (self.pb('upperarm_l').bone.length + self.pb('lowerarm_l').bone.length) * .962      # the elbows stay a little bent
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            u = (up + X * -sx * .20).normalized()
            x = sx * .050 - u.x * .070 - sh.x
            r = math.sqrt(far ** 2 - x ** 2)
            wrist = sh + Vector((x, r * math.sin(a), r * math.cos(a)))
            at = wrist + u * .070 + palm * .022
            self.cup(s, at, palm, u, Vector((sx * .9, -math.cos(a), math.sin(a))))
            mid += at / 2
        m = Matrix.Rotation(t, 4, 'X') @ Matrix.Rotation(rad(-90), 4, 'Y')       # the upper head lies on the palms
        c = mid + Vector((0, math.cos(t), math.sin(t))) * .045 - palm * .074
        m.translation = Vector((0, c.y, c.z))
        self.moving['bell_l'].matrix_world = m

    # --- overhead press --------------------------------------------------------------------------------

    def build_dbstandpress(self):
        for s in 'lr':
            self.dumbbell(s, .90)

    def pose_dbstandpress(self, p):
        self._stand(-2)
        self.turn('head', X, 2)
        self.shrug(up=16 * p)
        for s, sx in (('l', 1), ('r', -1)):
            d = swing((sx * .80, -.52, -.52), (sx * .10, -.02, 1), p)
            turn = rad(24 * (1 - p))                                # the palms turn forward on the way up
            self.arm(s, d, Vector((-sx * (.02 + .03 * p), .03, 1)), Vector((-sx * math.cos(turn), math.sin(turn), 0)))

    # --- arnold press ----------------------------------------------------------------------------------

    def build_arnold(self):
        self.build_dbpress()

    def pose_arnold(self, p):
        self._incline_body()
        self.shrug(up=16 * p, lean=self.BENCH - 90)
        side, high = rad(14 + 66 * soft(p / .80)), rad(-48 + 128 * p)       # the elbows open to the side while they rise
        turn = rad(180 * p)                                        # from palms toward the face to palms forward
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(side) * math.cos(high), -math.cos(side) * math.cos(high), math.sin(high)))
            self.arm(s, d, Vector((-sx * (.02 + .10 * p), .02, 1)), Vector((sx * math.cos(turn), math.sin(turn), 0)))

    # --- front raise -----------------------------------------------------------------------------------

    def build_frontraise(self):
        self.build_lateral()

    def pose_frontraise(self, p):
        self._stand(-2)
        self.shrug(up=12 * soft(p * 1.1 - .1), back=3)
        a, bend = rad(17 + 73 * p), rad(12)
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * .04, -math.sin(a), -math.cos(a)))
            fwd = Vector((0, -math.cos(a), math.sin(a)))
            self.arm(s, d, d * math.cos(bend) + fwd * math.sin(bend), X * -sx)

    # --- reverse fly -----------------------------------------------------------------------------------

    FLY_LEAN = 74

    def build_reversefly(self):
        for s in 'lr':
            self.dumbbell(s, .72)

    def pose_reversefly(self, p):
        self.reset()
        self.trunk(self.legs(3, 28, .150, 12), self.FLY_LEAN)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -10)
        self.feet((.150, 0), 12)
        self.shrug(back=-6 + 20 * soft(p), lean=self.FLY_LEAN)
        t = rad(self.FLY_LEAN)
        front, long = Vector((0, -math.cos(t), -math.sin(t))), Vector((0, -math.sin(t), math.cos(t)))
        a, bend = rad(5 + 82 * p), rad(18)
        hang = (-Z).lerp(front, soft(p * 2)).normalized()           # the arms hang straight down, then open square to the trunk
        for s, sx in (('l', 1), ('r', -1)):
            d = hang * math.cos(a) + X * sx * math.sin(a)
            shut = hang * math.sin(a) - X * sx * math.cos(a)
            self.arm(s, d, d * math.cos(bend) + shut * math.sin(bend), long)

    # --- shrug -----------------------------------------------------------------------------------------

    def build_shrugs(self):
        for s in 'lr':
            self.dumbbell(s, 1.0)

    def pose_shrugs(self, p):
        self._stand(2)
        self.shrug(up=-5 + 31 * p, back=3)
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * .19, .01, -1)), Vector((sx * .14, -.07, -1)), -Y)

    # --- incline curl ----------------------------------------------------------------------------------

    def build_inclinecurl(self):
        self.BENCH = 55
        for s in 'lr':
            self.dumbbell(s, .62)
        self._incline_bench()

    def pose_inclinecurl(self, p):
        self._incline_body()
        self.shrug(back=3, lean=self.BENCH - 90)
        flex = rad(8 + 122 * p)
        for s, sx in (('l', 1), ('r', -1)):                         # the upper arms hang straight down, behind the body
            d = Vector((sx * .18, -.02 - .05 * soft(p), -1))
            e = Vector((sx * (.20 - .08 * p + .16 * math.sin(math.pi * p)), -math.sin(flex), -math.cos(flex)))      # round the hips
            self.arm(s, d, e, Vector((sx, .10 * (1 - p), 0)))

    # --- concentration curl ----------------------------------------------------------------------------

    def _concentration_body(self, lean):
        self.reset()
        self.trunk((0, 0, .475), lean)
        self.turn('neck_01', X, -.10 * lean)
        self.turn('head', X, -.12 * lean)
        self.feet((.350, -.350), 32, .3)
        self._one_blade('l', 0, -8, lean)

    def build_concentration(self):
        self.dumbbell('l', .80)
        self._concentration_body(45)
        hip, knee, co = self.head('thigh_l'), self.head('calf_l'), self.torso()
        self.seat_top = float(co[(abs(co[:, 0]) < .15) & (co[:, 1] > -.10) & (co[:, 1] < .2), 2].min()) + .012
        self.flat_bench(0, -.12, .92, self.seat_top)
        q = hip.lerp(knee, .80)                                     # the elbow leans on the inside of the thigh, a hand's width behind the knee
        near = (abs(co[:, 1] - q.y) < .035) & (abs(co[:, 2] - q.z - .02) < .035) & (abs(co[:, 0] - q.x) < .12)
        self.lean_on = Vector((float(co[near, 0].min()) - .046, q.y, q.z + .02))
        lo, hi, upper = 20.0, 80.0, self.pb('upperarm_l').bone.length
        for _ in range(16):                                         # the trunk leans as far as that takes
            mid = (lo + hi) / 2
            self._concentration_body(mid)
            lo, hi = (mid, hi) if (self.head('upperarm_l') - self.lean_on).length > upper else (lo, mid)
        self.concentration_lean = lo

    def pose_concentration(self, p):
        self._concentration_body(self.concentration_lean)
        d = self.lean_on - self.head('upperarm_l')
        flex, ahead = rad(10 + 97 * p), Vector((-.42, -.91, 0)).normalized()       # up toward the other shoulder
        self.arm('l', d, ahead * math.sin(flex) - Z * math.cos(flex), Z.cross(ahead))
        self._hand_on_thigh('r', .330)

    def _one_blade(self, s, up=0.0, back=0.0, lean=0.0):
        """Like `shrug`, for one shoulder."""
        t, sx = Matrix.Rotation(rad(lean), 3, 'X'), 1 if s == 'l' else -1
        self.turn(f'clavicle_{s}', t @ Y, -sx * up)
        self.turn(f'clavicle_{s}', t @ Z, sx * back)

    def _hand_on_thigh(self, s, along, lay=(.0158, -.0164, .0125, -3.1, 1.8, -27.3, .88)):
        """The free hand lies on the thigh, `along` from the hip joint."""
        sx = 1 if s == 'l' else -1
        hip, knee = self.head(f'thigh_{s}'), self.head(f'calf_{s}')
        u = (knee - hip).normalized()
        n = (Z - u * u.z).normalized()
        co = self.torso()
        v = co - np.array(hip)
        off = v @ np.array(n)
        near = (abs(v @ np.array(u) - along) < .03) & (abs(v[:, 0] - u.x * along) < .05) & (abs(off) < .13)
        high = float(off[near].max())
        self.cup(s, hip + u * along + n * (high + .004), -n, u + X * -sx * .15, Vector((sx * .55, .60, -.55)), self.loose,
                 lay if s == 'r' else tuple(v * f for v, f in zip(lay, (1, 1, -1, -1, 1, -1, 1))))

    # --- overhead triceps extension --------------------------------------------------------------------

    def _on_bench(self, lean=2):
        self.reset()
        self.trunk((0, 0, .53), lean)
        self.turn('head', X, -lean)
        self.feet((.23, -.36), 16, .3)

    def _bench_end(self):
        self._on_bench()
        co = self.torso()
        on = (abs(co[:, 0]) < .15) & (co[:, 1] > -.12) & (co[:, 1] < .2)
        self.seat_top = float(co[on, 2].min()) + .012
        self.flat_bench(0, -.16, .92, self.seat_top)

    def build_overheaddb(self):
        self.dumbbell('l', .95)
        self._bench_end()

    def pose_overheaddb(self, p):
        self._on_bench(0)
        self.turn('head', X, 3)
        self.shrug(up=16)
        flex, mid = rad(118 - 106 * p), Vector()
        for s, sx in (('l', 1), ('r', -1)):                         # palms under the upper head of the dumbbell, fingers to the back
            sh = self.head(f'upperarm_{s}')
            la, lf = self.pb(f'upperarm_{s}').bone.length, self.pb(f'lowerarm_{s}').bone.length
            d = Vector((sx * (.02 - .13 * p), -.13 + .06 * p, 1)).normalized()          # the elbows point forward and close in a little
            elbow = sh + d * la
            e = Matrix.Rotation(-flex, 3, 'X') @ Vector((0, d.y, d.z)).normalized()
            up, x = Vector((-sx * .20, 1, -.10 - .25 * (1 - p))).normalized(), sx * .050
            side = x - up.x * .070 - elbow.x
            e = Vector((side / lf, *(e.yz.normalized() * math.sqrt(1 - (side / lf) ** 2))))
            at = elbow + e * lf + up * .070 + Z * .022
            self.cup(s, at, Z, up, elbow - (sh + elbow + e * lf) / 2)
            mid += at / 2
        m = Matrix.Rotation(rad(-90), 4, 'Y')                       # it hangs straight down
        m.translation = Vector((0, mid.y + .045, mid.z - .074))
        self.moving['bell_l'].matrix_world = m

    # --- triceps kickback ------------------------------------------------------------------------------

    KICK_LEAN = 68

    def _kick_body(self):
        self.reset()
        self.trunk((0, .06, .850), self.KICK_LEAN)
        self.turn('neck_01', X, -9)
        self.turn('head', X, -11)
        self.shrug(back=6, lean=self.KICK_LEAN)
        z = self.rig.data.bones['foot_l'].head_local.z
        self.leg('l', Vector((.110, .26, z)), Vector((.02, -1, 0)), 0, 5)
        self.leg('r', Vector((-.125, -.06, z)), Vector((-.10, -1, 0)), 0, 7)

    def build_kickback(self):
        self.dumbbell('l', .66)
        self._kick_body()
        self._bench_behind(self.head('upperarm_r').y - .075, .46)

    def pose_kickback(self, p):
        self._kick_body()
        sh, g = self.head('upperarm_r'), rad(self.KICK_LEAN)
        self.plant('r', Vector((-.165, sh.y - .015, self.pad_top + .028)), -Y, Vector((-.7, .7, 0)))
        d = Vector((.27, math.sin(g), -math.cos(g))).normalized()   # level with the trunk, all the way
        fold = rad(self.KICK_LEAN + 2 - (self.KICK_LEAN - 4) * p)   # until the forearm hangs down
        e = Matrix.Rotation(-fold, 3, 'X') @ Vector((0, d.y, d.z)).normalized()
        self.arm('l', d, Vector((.12, e.y, e.z)), self._index_side(e))

    # --- goblet squat ----------------------------------------------------------------------------------

    def build_goblet(self):
        self.reset()
        bell = self.empty('bell_l')
        k = 1.20
        self.rod('Handle l', (-.07, 0, 0), (.07, 0, 0), .0165, 'steel', bell)
        for sx in (-1, 1):
            self.rubber_disc(f'Head l{sx}', sx * .064, sx * .158, .072 * k, bell, hub=False)
            self.rod(f'Cap l{sx}', (sx * .150, 0, 0), (sx * .1605, 0, 0), .036 * k, 'accent', bell, bevel=.003)
        co = self.torso()
        z = 1.262
        chest = float(co[(abs(co[:, 0]) < .09) & (abs(co[:, 2] - z) < .16), 1].min())
        self.bar_rest = Vector((0, chest - .072 * k - .006, z))
        self.UPRIGHT, self.balance = (1, 3), Vector((0, -.120, 1.30))    # body and dumbbell together stay over the feet

    def pose_goblet(self, p):
        at, r = self._squat_body(p)
        m = (r @ Matrix((Z, Y, -X)).transposed()).to_4x4()          # the dumbbell stands upright on the chest
        m.translation = at
        self.moving['bell_l'].matrix_world = m
        head = at + r @ Z * .105
        self.shrug(back=-8, lean=self.lean)
        for s, sx in (('l', 1), ('r', -1)):                         # both palms around the upper head
            self.cup(s, head + r @ Vector((sx * .087, -.012, -.012)), r @ Vector((-sx, .10, .22)), r @ Vector((sx * .14, -.62, .85)),
                     r @ Vector((sx * .30, .10, -1)), self.loose)

    # --- romanian deadlift -----------------------------------------------------------------------------

    def build_dbrdl(self):
        for s in 'lr':
            self.dumbbell(s, .86)
        self.BAR_LINE = -.150
        self._straight(self.HINGE, .175, .062, .02)

    def pose_dbrdl(self, p):
        at = self._pull(p)
        for s, sx in (('l', 1), ('r', -1)):
            axis = Vector((-sx, -.12, 0)).normalized()
            hand = at + X * sx * .175
            self.hold(s, hand, axis, -Z, Vector((sx * .5, 1, .1)), 1.0)
            m = axis.to_track_quat('X', 'Z').to_matrix().to_4x4()
            m.translation = hand
            self.moving['bell_' + s].matrix_world = m

    # --- reverse lunge ---------------------------------------------------------------------------------

    def build_reverselunge(self):
        self.build_lunge()

    def pose_reverselunge(self, p):
        self._reverse_body(p)
        self._bells_down()

    def _reverse_body(self, p):
        """The front foot stays, the other one steps back and lands on its toes."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        go, sink = soft(p / .50), soft((p - .10) / .90)
        tip = 60 * soft(p / .55)
        back = self._on_toes(tip) + Vector((0, self.STRIDE * go, .055 * math.sin(math.pi * go) ** 1.2))
        high, low = z0 + (a + c) * .9965, z0 + a * .995 + c * self.LUNGE[1]
        self._staggered(Vector((0, 0, z0)), back, (self.STRIDE + self.LUNGE[0]) * soft((p - .22) / .78), high + (low - high) * sink, 2 + 8 * sink, tip)

    # --- walking lunge ---------------------------------------------------------------------------------

    def build_walkinglunge(self):
        self.build_lunge()
        self._lane(2 * self.STRIDE, -.86, .95, gap=.44, rise=-.62)

    def pose_walkinglunge(self, p):
        """Two steps, one with each leg. The picture walks along, so the floor passes below the feet."""
        half = p >= .5 and p < 1
        w = (p * 2) % 1.0
        near, far_side = ('r', 'l') if half else ('l', 'r')         # near: the foot in front when a step begins
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        far, step, behind = (a + c) * .9965, self.STRIDE, self.STRIDE + self.LUNGE[0]
        hip = -step * soft(w)                                       # from low to low, from above one foot to above the other
        tip = 60 * soft((w - .52) / .46)
        toes = self._on_toes(tip)
        stand = Vector((0, -behind + toes.y, toes.z))
        go = soft((w - .10) / .62)
        lift = self._on_toes(60 * (1 - soft((w - .06) / .42)))
        swing = Vector((0, step - behind + self._on_toes(60).y * (1 - go) - 2 * step * go, max(lift.z + .055 * math.sin(math.pi * go) ** 1.2, z0)))
        rock = 60 * (1 - soft((w - .06) / .42)) - 14 * math.sin(math.pi * soft((w - .40) / .36))
        high, low = z0 + (a + c) * .985, z0 + a * .995 + c * self.LUNGE[1]
        z = low + (high - low) * soft(1 - abs(2 * w - 1))
        side = .110 - b['thigh_l'].head_local.x
        for q in (stand, swing):
            z = min(z, q.z + math.sqrt(max(far * far - side * side - (hip - q.y) ** 2, .01)))
        lean = 8 - 4 * math.sin(math.pi * w)
        self.trunk((0, 0, z), lean)
        self.turn('head', X, -.6 * lean)
        for s, foot, turn in ((near, stand, tip), (far_side, swing, rock)):
            sx = 1 if s == 'l' else -1
            self.leg(s, Vector((sx * .110, foot.y - hip, foot.z)), Vector((sx * .035, -1, -.12)), turn, 3)
        self._bells_down()
        self._lane_goes(step * half - hip)

    # --- step-up ---------------------------------------------------------------------------------------

    BOX = .40

    def build_stepup(self):
        for s in 'lr':
            self.dumbbell(s, .86)
        h = self.BOX
        self.box('Box', (.62, .42, h - .022), (0, -.105, (h - .022) / 2), 'frame', bevel=.012)
        self.box('Box top', (.60, .40, .024), (0, -.105, h - .012), 'rubber', bevel=.008)
        self._shoe_side()

    def pose_stepup(self, p):
        self._stepup_body(p)
        self._bells_down()

    def _stepup_body(self, p):
        """The front leg lifts the body, the other foot follows and only touches the box at the top."""
        self.reset()
        b = self.rig.data.bones
        far, z0 = (b['calf_l'].length + b['thigh_l'].length) * .9965, b['foot_l'].head_local.z
        front = Vector((.110, 0, self.BOX + z0))
        q = soft(p * 1.5)
        hip = Vector((0, .235 - .215 * q, 0))
        low, high = z0 + .045 + math.sqrt((far * .985) ** 2 - .20 ** 2), front.z + far - .004
        hip.z = min(low + (high - low) * p ** 1.08, front.z + math.sqrt(far ** 2 - (hip.y - front.y) ** 2 - .01 ** 2))
        lean = 21 - 18 * q
        tip = 24 + 30 * soft(p / .22) - 54 * soft((p - .30) / .55)
        rear = self._on_toes(tip)
        stand = Vector((-.110, .440 + rear.y, rear.z))
        up, on = soft((p - .22) / .38), soft((p - .38) / .60)
        end = Vector((-.110, .012, self.BOX + z0 + .002))
        foot = Vector((-.110, stand.y + (end.y - stand.y) * on, stand.z + (end.z - stand.z) * up + .085 * math.sin(math.pi * soft((p - .22) / .78))))
        self.trunk(hip, lean)
        self.turn('neck_01', X, -.15 * lean)
        self.turn('head', X, -.20 * lean)
        self.leg('l', front, Vector((.03, -1, 0)), 0, 4)
        self.leg('r', foot, Vector((-.03, -1, .10)), tip, 4)

    # --- farmer's walk ---------------------------------------------------------------------------------

    STEPS, ON_FLOOR = 4, .62        # steps in one round; how much of its cycle a foot is on the floor

    def _foot_way(self, w, reach):
        """One foot over one cycle: how far behind the hips it is, how high it is lifted, how it is tipped, how far the toes bend."""
        w, on = w % 1.0, self.ON_FLOOR
        if w < on:
            tip = flow(w, (0, .10, .34, on), (-17, 0, 1, 46), {3: 190})
            return -reach + 2 * reach * w / on, 0, tip, max(tip, 0)
        s = (w - on) / (1 - on)
        m = 2 * reach * (1 - on) / on                               # it leaves the floor as fast as the floor goes, and lands so
        y = reach * (1 + 2 * s) * (1 - s) ** 2 + m * s * (1 - s) ** 2 - reach * s * s * (3 - 2 * s) + m * s * s * (s - 1)
        tip = flow(s, (0, .16, .62, .88, 1), (46, 52, -4, -18, -17), {0: 60})
        toes = max(tip, 0) * (1 - soft(s / .4))
        return y, .030 * math.sin(math.pi * s) ** 1.3 + .085 * math.sin(rad(max(tip, 0) - toes)), tip, toes      # the tip of the shoe clears the floor

    def _walked(self, reach):
        return self.STEPS / 2 * 2 * reach / self.ON_FLOOR

    def _walk(self, p, reach, lean=2.5, half=.090):
        """Hips, trunk and legs. Returns where in its cycle the left foot is."""
        w = p * self.STEPS / 2
        b = self.rig.data.bones
        z0, far, rest = b['foot_l'].head_local.z, (b['thigh_l'].length + b['calf_l'].length), b['thigh_l'].head_local.x
        turn = 11 * reach * math.cos(2 * math.pi * w)               # the hips go with the leg in front, the chest against them
        side = .014 * math.cos(2 * math.pi * (w - .31))
        feet = {}
        for s, sx, k in (('l', 1, w), ('r', -1, w + .5)):
            y, up, tip, toes = self._foot_way(k, reach)
            feet[s] = Vector((sx * half, y, z0 + up)) + self._rolled(tip), tip, toes
        tops = [z0 + far * .995]
        for s, sx in (('l', 1), ('r', -1)):
            q = feet[s][0]
            dy, dx = q.y + sx * math.sin(rad(turn)) * rest, q.x - side - sx * rest
            tops.append(q.z + math.sqrt((far * .9985) ** 2 - dy * dy - dx * dx))
        self.reset()
        self.trunk((side, 0, lowest_of(*tops)), lean)
        self.turn('pelvis', Z, -turn)
        for n in ('spine_01', 'spine_02', 'spine_03'):
            self.turn(n, Z, turn * .55)
        self.turn('head', Z, -turn * .6)
        self.turn('head', X, -.5 * lean)
        for s, sx in (('l', 1), ('r', -1)):
            at, tip, toes = feet[s]
            self.leg(s, at, Vector((sx * .05, -1, .1)), tip, 4)
            self.bend_toes(s, -toes)
        self._lane_goes(p * self._walked(reach))
        return w

    def build_carrydb(self):
        for s in 'lr':
            self.dumbbell(s, 1.16)
        self._lane(self._walked(.255), -.78, .56)

    def pose_carrydb(self, p):
        self._walk(p, .255)
        self.shrug(back=5, lean=2)
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * .25, .02, -1)), Vector((sx * .15, -.04, -1)), -Y)
