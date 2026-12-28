# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with dumbbells."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, MAT, UP_FIRST, X, Y, Z, flow, frame3, lowest_of, positions, rad, soft, swing, update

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
        beats=DOWN_FIRST, az=46, el=9, at=(0, -.05, .86), dist=8.6, lens=95),
    'dbrdl': dict(id='dumbbell-romanian-deadlift', name='Romanian deadlift', equipment='Dumbbells', working=['hamstrings', 'glutes'], helping=['lower back'],
        beats=DOWN_FIRST, az=118, el=9, at=(0, -.06, .84), dist=8.8, lens=95),
    'reverselunge': dict(id='dumbbell-reverse-lunge', name='Reverse lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, .3, .84), dist=9.0, lens=95),
    'walkinglunge': dict(id='dumbbell-walking-lunge', name='Walking lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=[(1.65, 1), (.25, 1), (1.65, 0), (.25, 0)], az=66, el=8, at=(0, -.02, .9), dist=10.8, lens=95, keys=33),
    'stepup': dict(id='dumbbell-step-up', name='Step-up', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings'],
        beats=UP_FIRST, az=68, el=8, at=(0, .12, 1.06), dist=11.0, lens=95),
    'carrydb': dict(id='dumbbell-farmers-walk', name="Farmer's walk", equipment='Dumbbells', working=['forearms', 'traps'], helping=['abs', 'obliques', 'glutes'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=52, el=7, at=(0, 0, .9), dist=10.6, lens=95, keys=49),
    'splitsquat': dict(id='dumbbell-split-squat', name='Split squat', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, .3, .84), dist=8.8, lens=95),
    'inclinerow': dict(id='dumbbell-chest-supported-row', name='Chest-supported row', equipment='Dumbbells', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=122, el=14, at=(0, .02, .62), dist=9.0, lens=95),
    'bentdbrow': dict(id='dumbbell-bent-over-row', name='Bent-over row', equipment='Dumbbells', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=126, el=16, at=(0, -.12, .8), dist=8.8, lens=95),
    'onelateral': dict(id='dumbbell-single-arm-lateral-raise', name='Single-arm lateral raise', equipment='Dumbbell', working=['side delts'], helping=[],
        beats=UP_FIRST, az=24, el=7, at=(-.02, -.05, .96), dist=9.0, lens=95),
    'seatedlateral': dict(id='dumbbell-seated-lateral-raise', name='Seated lateral raise', equipment='Dumbbells', working=['side delts'], helping=[],
        beats=UP_FIRST, az=30, el=11, at=(0, .06, .72), dist=8.4, lens=95),
    'inclinefly': dict(id='dumbbell-incline-fly', name='Incline fly', equipment='Dumbbells', working=['chest'], helping=['front delts'],
        beats=DOWN_FIRST, az=40, el=16, at=(0, .06, .74), dist=9.4, lens=90),
    'floorpress': dict(id='dumbbell-floor-press', name='Floor press', equipment='Dumbbells', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=50, el=20, at=(0, .06, .3), dist=8.6, lens=94),
    'onelegrdl': dict(id='dumbbell-single-leg-romanian-deadlift', name='Single-leg Romanian deadlift', equipment='Dumbbell', working=['glutes', 'hamstrings'], helping=['lower back'],
        beats=DOWN_FIRST, az=108, el=10, at=(0, .1, .84), dist=9.6, lens=95),
    'dbcalf': dict(id='dumbbell-standing-calf-raise', name='Standing calf raise', equipment='Dumbbells', working=['calves'], helping=[],
        beats=UP_FIRST, az=126, el=9, at=(0, .02, 1.0), dist=9.3, lens=95),
    'dbskull': dict(id='dumbbell-skullcrusher', name='Skullcrusher', equipment='Dumbbells', working=['triceps'], helping=[],
        beats=UP_FIRST, az=62, el=14, at=(0, .16, .62), dist=9.0, lens=95),
    'dbpreacher': dict(id='dumbbell-preacher-curl', name='Preacher curl', equipment='Dumbbell', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=52, el=13, at=(0, -.14, .74), dist=8.8, lens=92),
    'dbdecline': dict(id='dumbbell-decline-bench-press', name='Decline bench press', equipment='Dumbbells', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=40, el=26, at=(0, .06, .6), dist=9.0, lens=92),
    'dbdeadlift': dict(id='dumbbell-deadlift', name='Deadlift', equipment='Dumbbells', working=['glutes', 'hamstrings'], helping=['lower back', 'quads', 'traps', 'forearms'],
        beats=UP_FIRST, az=112, el=10, at=(0, .02, .9), dist=9.8, lens=95),
    'spidercurl': dict(id='dumbbell-spider-curl', name='Spider curl', equipment='Dumbbells', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=58, el=9, at=(0, .02, .62), dist=9.2, lens=90),
    'dbsquat': dict(id='dumbbell-squat', name='Squat', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings'],
        beats=DOWN_FIRST, az=52, el=8, at=(0, -.02, .88), dist=9.8, lens=90),
    'squeezepress': dict(id='dumbbell-squeeze-press', name='Squeeze press', equipment='Dumbbells', working=['chest'], helping=['triceps', 'front delts'],
        beats=DOWN_FIRST, az=44, el=17, at=(0, .1, .68), dist=9.0, lens=92),
    'yraise': dict(id='dumbbell-y-raise', name='Y raise', equipment='Dumbbells', working=['side delts', 'traps'], helping=['rear delts'],
        beats=UP_FIRST, az=112, el=17, at=(0, -.14, .7), dist=9.4, lens=90),
    'dbuprightrow': dict(id='dumbbell-upright-row', name='Upright row', equipment='Dumbbells', working=['side delts', 'traps'], helping=['front delts', 'biceps'],
        beats=UP_FIRST, az=26, el=8, at=(0, 0, .92), dist=9.2, lens=90),
    'crosshammer': dict(id='dumbbell-cross-body-hammer-curl', name='Cross-body hammer curl', equipment='Dumbbells', working=['biceps', 'forearms'], helping=[],
        beats=UP_FIRST, az=30, el=7, at=(0, -.05, .92), dist=9.2, lens=92),
    'zottman': dict(id='dumbbell-zottman-curl', name='Zottman curl', equipment='Dumbbells', working=['biceps', 'forearms'], helping=[],
        beats=[(1.3, 1), (.7, 1), (2.2, 0), (.8, 0)], az=34, el=7, at=(0, -.05, .92), dist=9.2, lens=92, keys=25),
    'dbreversecurl': dict(id='dumbbell-reverse-curl', name='Reverse curl', equipment='Dumbbells', working=['biceps', 'forearms'], helping=[],
        beats=UP_FIRST, az=38, el=7, at=(0, -.05, .92), dist=9.2, lens=92),
    'dbwrist': dict(id='dumbbell-wrist-curl', name='Wrist curl', equipment='Dumbbell', working=['forearms'], helping=[],
        beats=UP_FIRST, az=60, el=17, at=(0, -.1, .6), dist=8.4, lens=90),
    'reversewrist': dict(id='dumbbell-reverse-wrist-curl', name='Reverse wrist curl', equipment='Dumbbell', working=['forearms'], helping=[],
        beats=UP_FIRST, az=60, el=17, at=(0, -.1, .6), dist=8.4, lens=90),
    'renegade': dict(id='dumbbell-renegade-row', name='Renegade row', equipment='Dumbbells', working=['lats', 'upper back'], helping=['biceps', 'rear delts', 'abs'],
        beats=UP_FIRST, az=116, el=17, at=(0, -.7, .34), dist=9.4, lens=92),
    'onecalf': dict(id='dumbbell-single-leg-calf-raise', name='Single-leg calf raise', equipment='Dumbbell', working=['calves'], helping=[],
        beats=UP_FIRST, az=136, el=8, at=(0, -.1, 1.0), dist=10.8, lens=92),
    'dbthrust': dict(id='dumbbell-hip-thrust', name='Hip thrust', equipment='Dumbbell', working=['glutes'], helping=['hamstrings', 'quads'],
        beats=UP_FIRST, az=60, el=12, at=(0, -.1, .42), dist=8.6, lens=95),
    'curtsy': dict(id='dumbbell-curtsy-lunge', name='Curtsy lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['outer hips', 'inner thighs'],
        beats=DOWN_FIRST, az=34, el=8, at=(0, .16, .88), dist=10.6, lens=95),
    'laterallunge': dict(id='dumbbell-lateral-lunge', name='Lateral lunge', equipment='Dumbbells', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=16, el=8, at=(.32, 0, .87), dist=10.8, lens=95),
    'sidebend': dict(id='dumbbell-side-bend', name='Side bend', equipment='Dumbbell', working=['obliques'], helping=['abs'],
        beats=DOWN_FIRST, az=-20, el=7, at=(.02, 0, .92), dist=10.4, lens=95),
    'carrysuit': dict(id='dumbbell-suitcase-carry', name='Suitcase carry', equipment='Dumbbell', working=['obliques', 'abs'], helping=['forearms', 'traps', 'glutes'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=30, el=7, at=(0, 0, .9), dist=10.6, lens=95, keys=49),
}


class Dumbbells:
    # --- incline bench press ------------------------------------------------------------------------

    def build_incline(self):
        for s in 'lr':
            self.dumbbell(s)
        self._incline_bench()

    def _incline_bench(self, long=.84):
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
        self.box('Back pad', (.29, long, thick), top - n * thick / 2 + u * (along + .01 + long / 2), 'pad', self.BENCH, bevel=.026)
        butt = (abs(co[:, 0]) < .2) & (abs(co[:, 1]) < .12)
        sz = float(co[butt, 2].min()) + .012
        self.seat_top = sz
        self.box('Seat pad', (.29, .33, .075), (0, -.17, sz - .035), 'pad', -6, bevel=.026)
        spine = top - n * (thick + .03)
        a, b = spine + u * (along + .08), spine + u * (along + long - .10)
        self.box('Back rail', (.06, long - .14, .05), (a + b) / 2, 'frame', self.BENCH, bevel=.008)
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

    def _split_body(self, p, shin=(-3, 12), line=None):
        """line: where a bar on the back goes straight up and down, the trunk leans as far as that takes."""
        self.reset()
        b = self.rig.data.bones
        shin, thigh = rad(shin[0] + (shin[1] - shin[0]) * p), rad(14 + 71 * p)
        y = -b['calf_l'].length * math.sin(shin) + b['thigh_l'].length * math.sin(thigh)
        z = b['foot_l'].head_local.z + b['calf_l'].length * math.cos(shin) + b['thigh_l'].length * math.cos(thigh)
        lean = 8 + 8 * p
        if line is not None:
            v = self.bar_rest - self.hip0
            lean = math.degrees(math.acos((line - y) / math.hypot(v.y, v.z)) - math.atan2(v.z, v.y))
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

    # --- used by several of the following --------------------------------------------------------------

    def build_dbwrist(self):
        self.dumbbell('l', .62)
        self._build_wrist()

    def _one_wrist(self, palm_up, deg):
        self._wrist_body(self.wrist_lean)
        at = self._wrist_hand('l', palm_up, deg)
        self.moving['bell_l'].matrix_world = Matrix.Translation(at)
        self._hand_on_thigh('r', .330, (.0239, -.0011, -.0102, -18.8, 8.1, -17.9, .91))

    PRONE = 40                      # degrees the bench stands up from level

    def _prone_body(self, p):
        self.reset()
        lean = 90 - self.PRONE
        self.trunk(self.prone_hip, lean)
        self.turn('neck_01', X, -6)
        self.turn('head', X, -9)
        self.shrug(back=-8 + 26 * soft(p), lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.prone_foot + X * sx * .200, Vector((sx * .25, -1, -.2)), self.PRONE_TIP, 6)

    PRONE_TIP = 34

    def _prone_bench(self):
        """A sloping bench for the chest. Finds where the hips and feet are."""
        self._shoe_side()
        g, b = rad(self.PRONE), self.rig.data.bones
        u, n = Vector((0, -math.cos(g), math.sin(g))), Vector((0, math.sin(g), math.cos(g)))          # up along the pad, and out of it
        self.prone_hip = Vector((0, 0, 1))
        self.prone_foot = Vector((0, .5, .1))
        self._prone_body(0)
        co = self.torso() - np.array(self.prone_hip)
        up = co @ np.array(u)
        on = (abs(co[:, 0]) < .13) & (up > .16) & (up < .52)
        deep = float((co[on] @ np.array(n)).min()) + .005           # the chest presses into the pad a little
        long, thick, seat = .84, .075, .450
        lo = .52 - long                                             # the pad ends below the collarbones
        # Its lower end is at the height of the seat; from there follows how high the hips are.
        self.prone_hip.z = seat - (u * lo + n * deep).z
        foot = self._on_toes(self.PRONE_TIP)
        reach = (b['thigh_l'].length + b['calf_l'].length) * .985
        self.prone_foot = Vector((0, math.sqrt(reach ** 2 - (self.prone_hip.z - foot.z) ** 2 - .10 ** 2), foot.z))
        at = lambda along, off: self.prone_hip + u * along + n * (deep - off)
        self.box('Bench pad', (.29, long, thick), at(lo + long / 2, thick / 2), 'pad', -self.PRONE, bevel=.026)
        a, c = at(lo + .06, thick + .03), at(lo + long - .10, thick + .03)
        self.box('Back rail', (.06, .70, .05), (a + c) / 2, 'frame', -self.PRONE, bevel=.008)
        end = at(lo, 0)
        self.box('Seat', (.29, .30, thick), (0, end.y + .165, seat - .045), 'pad', bevel=.026)
        self.box('Rail', (.07, end.y - c.y + .30, .06), (0, (end.y + c.y) / 2 + .10, .075), 'frame', bevel=.01)
        self.box('Foot front', (.58, .07, .05), (0, c.y - .02, .025), 'frame', bevel=.01)
        self.box('Foot rear', (.40, .07, .05), (0, end.y + .22, .025), 'frame', bevel=.01)
        self.rod('Post', (0, end.y + .14, .08), (0, end.y + .12, seat - .08), .032, 'frame', bevel=.004)
        self.rod('Strut', (0, c.y + .02, .09), c - u * .06, .026, 'steel', bevel=.003)

    # --- split squat -----------------------------------------------------------------------------------

    def build_splitsquat(self):
        self.build_lunge()

    def pose_splitsquat(self, p):
        self.reset()
        front, back, y, z, tip = self._split_stance(p)
        self._staggered(front, back, y, z, 5 + 5 * p, tip)
        self._bells_down()

    # --- chest-supported row ---------------------------------------------------------------------------

    def build_inclinerow(self):
        for s in 'lr':
            self.dumbbell(s, .95)
        self._prone_bench()

    def pose_inclinerow(self, p):
        self._prone_body(p)
        for s, sx in (('l', 1), ('r', -1)):
            d = self.bend(s, (sx * .06, 0, -1), (sx * .42, .90, .06), p)       # toward the hips, elbows not far from the ribs
            self.arm(s, d, Vector((sx * (.03 - .02 * p), -.02 - .04 * p, -1)), Vector((-sx * .30, -1, 0)))

    # --- bent-over row ---------------------------------------------------------------------------------

    def build_bentdbrow(self):
        for s in 'lr':
            self.dumbbell(s, 1.0)
        self.ROW_LEAN = 54

    def pose_bentdbrow(self, p):
        self._row_body(p)
        for s, sx in (('l', 1), ('r', -1)):
            d = self.bend(s, (sx * .10, .02, -1), (sx * .40, .92, -.06), p)
            self.arm(s, d, Vector((sx * (.05 - .02 * p), -.04 - .10 * p, -1)), Vector((-sx * .20, -1, 0)))

    # --- single-arm lateral raise ----------------------------------------------------------------------

    def build_onelateral(self):
        self.dumbbell('l', .80)
        x, y = -.500, -.150
        self.stay = Vector((x, y, 1.12))                            # the other hand holds a stand
        self.box('Post foot', (.13, .74, .05), (x, y + .12, .025), 'frame', bevel=.01)
        self.rod('Post', (x, y, .04), (x, y, 1.56), .0205, 'frame')
        self.rod('Post cap', (x, y, 1.552), (x, y, 1.575), .024, 'accent', bevel=.004)
        self.box('Rear post', (.06, .06, 1.50), (x, y + .44, .75), 'frame', bevel=.008)
        self.box('Tie', (.045, .44, .045), (x, y + .22, 1.46), 'frame', bevel=.008)

    def pose_onelateral(self, p):
        self._raise_one(p)
        a, plane, bend = rad(11 + 77 * p), rad(18), rad(14)
        d = Vector((math.sin(a) * math.cos(plane), -math.sin(a) * math.sin(plane), -math.cos(a)))
        fwd = (-Y + d * d.y).normalized()
        self.arm('l', d, d * math.cos(bend) + fwd * math.sin(bend), -Y)

    # --- seated lateral raise --------------------------------------------------------------------------

    def build_seatedlateral(self):
        for s in 'lr':
            self.dumbbell(s, .74)
        self._bench_end()

    def pose_seatedlateral(self, p):
        self._on_bench(3)
        self.shrug(up=17 * soft(p * 1.1 - .1))
        a, plane, bend = rad(14 + 74 * p), rad(16 - 14 * (1 - p) ** 2), rad(14)
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a) * math.cos(plane), -math.sin(a) * math.sin(plane), -math.cos(a)))
            fwd = (-Y + d * d.y).normalized()
            self.arm(s, d, d * math.cos(bend) + fwd * math.sin(bend), -Y)

    # --- incline fly -----------------------------------------------------------------------------------

    def build_inclinefly(self):
        self.BENCH = 28
        for s in 'lr':
            self.dumbbell(s, .90)
        self._incline_bench()

    def pose_inclinefly(self, p):
        self._incline_press_body()
        a, bend = rad(7 + 82 * p), rad(20)                          # the elbow keeps its slight bend all the way
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a), -.06 - .10 * p, math.cos(a))).normalized()
            shut = Vector((-sx * math.cos(a), 0, math.sin(a)))
            self.arm(s, d, d * math.cos(bend) + shut * math.sin(bend), Vector((0, 1, .30)))

    # --- floor press -----------------------------------------------------------------------------------

    def build_floorpress(self):
        for s in 'lr':
            self.dumbbell(s)
        self._lie_down()
        self.exercise_mat(-.82, 1.02)

    def pose_floorpress(self, p):
        self._floor_body(self.flat, (0, 0, 0), self.nod)
        self._feet_flat(.150, -.47)
        self.shrug(back=8, lean=-90)
        long = self.rig.data.bones['upperarm_l'].length
        for s, sx in (('l', 1), ('r', -1)):
            drop = min((self.head(f'upperarm_{s}').z - MAT - .046) / long, .9)          # the upper arm comes to rest on the floor
            out = Vector((sx * .78, -.62, 0)).normalized() * math.sqrt(1 - drop * drop)
            d = self.bend(s, (sx * .10, -.06, 1), (out.x, out.y, -drop), p)
            turn = rad(8 + 22 * p)
            self.arm(s, d, Vector((-sx * .04, .02, 1)), Vector((-sx * math.cos(turn), math.sin(turn), 0)))

    # --- single-leg romanian deadlift ------------------------------------------------------------------

    def build_onelegrdl(self):
        self.dumbbell('r', .95)

    def pose_onelegrdl(self, p):
        """On the left leg, the weight in the right hand. The free leg stays in line with the trunk, the hips stay level."""
        self.reset()
        b = self.rig.data.bones
        lean, z0 = 4 + 74 * p, b['foot_l'].head_local.z
        a, c = b['calf_l'].length, b['thigh_l'].length
        shin, thigh = rad(3 + 1 * p), rad(5 + 17 * p)
        x = .050
        y, z = -a * math.sin(shin) + c * math.sin(thigh), a * math.cos(shin) + c * math.cos(thigh)
        hip = Vector((0, y, z0 + min(z, math.sqrt(((a + c) * .9965) ** 2 - y * y - (b['thigh_l'].head_local.x - x) ** 2))))
        self.trunk(hip, lean)
        self.turn('neck_01', X, -.10 * lean)
        self.turn('head', X, -.14 * lean)
        self.shrug(back=3, lean=lean)
        self.leg('l', Vector((x, 0, z0)), Vector((.03, -1, 0)), 0, 4)
        back = 9 + 66 * p
        long = (a + c) * (.955 + .035 * soft(p * 2))
        way = Matrix.Rotation(rad(back), 3, 'X') @ -Z
        self.leg('r', self.head('thigh_r') + way * long + X * .012, Matrix.Rotation(rad(back), 3, 'X') @ -Y, back + 10 * p, 3)
        sh, r = self.head('upperarm_r'), self.reach('r', .990)
        at = Vector((-.150 + .070 * soft(p * 1.3), -.185, 0))       # close to the standing leg, straight down
        at.z = sh.z - math.sqrt(r * r - (at - sh).xy.length_squared)
        self.hold('r', at, X, -Z, Vector((-.5, 1, .1)), 1.0)
        self.moving['bell_r'].matrix_world = Matrix.Translation(at)
        self.arm('l', Vector((.16 + .34 * p, .02 + .10 * p, -1)), Vector((.10 + .30 * p, -.10 + .10 * p, -1)), Vector((-.35, -1, 0)), False)
        self.fingers('l', self.loose)

    # --- standing calf raise ---------------------------------------------------------------------------

    def build_dbcalf(self):
        self.STEP = .10
        for s in 'lr':
            self.dumbbell(s, 1.0)
        self.box('Step', (.58, .30, .040), (0, -.112, self.STEP - .020), 'rubber', bevel=.010)
        self.box('Step box', (.52, .24, self.STEP - .038), (0, -.118, (self.STEP - .038) / 2), 'frame', bevel=.008)

    def pose_dbcalf(self, p):
        self._calf_body(-15 + 54 * p, .005)                   # over the balls of the feet
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * .19, .02, -1)), Vector((sx * .13, -.06, -1)), -Y)

    # --- skullcrusher ----------------------------------------------------------------------------------

    def build_dbskull(self):
        self.BENCH, self.seat = 0, .550
        for s in 'lr':
            self.dumbbell(s, .72)
        self._bench_body()
        co = self.torso()
        self.pad_top = float(co[(abs(co[:, 0]) < .13) & (co[:, 1] > -.10), 2].min()) + .006
        self.flat_bench(0, -.20, self.head('head').y + .24, self.pad_top)

    def pose_dbskull(self, p):
        """Palms face each other, the dumbbells come down beside the head."""
        self._bench_body()
        tilt = 5 + 13 * p
        bent = tilt + 7 + 106 * p
        lie = lambda a: Vector((0, math.sin(rad(a)), math.cos(rad(a))))
        for s, sx in (('l', 1), ('r', -1)):
            self.arm_to(s, .195, lie(tilt) + X * sx * .03, lie(bent), Vector((0, math.cos(rad(bent)), -math.sin(rad(bent)))), True)

    # --- preacher curl ---------------------------------------------------------------------------------

    def build_dbpreacher(self):
        self.dumbbell('l', .80)
        self._preacher_bench()

    def pose_dbpreacher(self, p):
        self._preacher_body()
        g = rad(self.PREACH)
        d, n = Vector((0, -math.cos(g), -math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))
        q = -g + rad(11 + 119 * p)
        self.arm_to('l', .200, d + X * .03, Vector((0, -math.cos(q), math.sin(q))), X, True)
        self.cup('r', self.preach_top + d * .150 + X * -.215 + n * .004, -n, d + X * .25, Vector((-1, .35, -.10)), self.loose)      # the other hand rests on the pad

    # --- decline bench press ---------------------------------------------------------------------------

    def build_dbdecline(self):
        self.BENCH = -self.DECLINE
        for s in 'lr':
            self.dumbbell(s)
        self._decline_bench()

    def pose_dbdecline(self, p):
        self._decline_body()
        for s, sx in (('l', 1), ('r', -1)):
            d = self.bend(s, (sx * .10, -.10, 1), (sx * .74, -.56, -.36), p)
            turn = rad(8 + 24 * p)
            self.arm(s, d, Vector((-sx * (.04 + .04 * p), -.02, 1)), Vector((-sx * math.cos(turn), math.sin(turn), 0)))

    # --- deadlift --------------------------------------------------------------------------------------

    def build_dbdeadlift(self):
        for s in 'lr':
            self.dumbbell(s, 1.20)
        self.TRAP = [(98, 77, 21), (76, 71, 17), (53, 56, 12), (33, 35, 8), (15, 15, 5), (5, 4, 4)]
        self.TRAP_GRIP, self.TRAP_HIGH, self.TRAP_DISC = .320, 0, .190      # beside the shins, half way up
        self._trap_way()

    def pose_dbdeadlift(self, p):
        at = self._beside(*self.trap(p))
        for s, sx in (('l', 1), ('r', -1)):
            hand = at + X * sx * self.TRAP_GRIP
            self.hold(s, hand, -Y, -Z, Vector((sx * .6, 1, .1)), 1.0)
            m = Matrix.Rotation(rad(-90), 4, 'Z')
            m.translation = hand
            self.moving['bell_' + s].matrix_world = m

    # --- spider curl -----------------------------------------------------------------------------------

    def build_spidercurl(self):
        self.PRONE = 47
        for s in 'lr':
            self.dumbbell(s, .64)
        self._prone_bench()

    def pose_spidercurl(self, p):
        self._prone_body(.25)
        flex = rad(9 + 116 * p)
        for s, sx in (('l', 1), ('r', -1)):                         # the upper arms hang straight down
            self.arm(s, Vector((sx * .06, -.03, -1)), Vector((sx * (.10 - .06 * p), -math.sin(flex), -math.cos(flex))), X * sx)

    # --- squat -----------------------------------------------------------------------------------------

    def build_dbsquat(self):
        for s in 'lr':
            self.dumbbell(s, .95)
        self.SQUAT_BENT, self.UPRIGHT, self.STANCE, self.TOE = (30, 87), (2, 2), .150, 14
        sh = self.rig.data.bones['upperarm_l'].head_local
        self.bar_rest, self.balance = Vector((0, sh.y, sh.z)), Vector((0, -.035, 1.33))      # trunk and dumbbells together stay over the feet

    def pose_dbsquat(self, p):
        self._squat_body(p)
        self.shrug(back=5, lean=self.lean)
        for s, sx in (('l', 1), ('r', -1)):                         # long arms, the dumbbells hang beside the legs
            self.arm(s, Vector((sx * (.25 + .13 * p), .02, -1)), Vector((sx * (.17 + .05 * p), -.06, -1)), -Y)

    # --- squeeze press ---------------------------------------------------------------------------------

    def build_squeezepress(self):
        self.build_dbbench()
        self._bench_body()
        co, sh = self.torso(), self.head('upperarm_l')
        y = sh.y - .115
        chest = float(co[(abs(co[:, 0]) < .14) & (abs(co[:, 1] - y) < .12) & (co[:, 2] > sh.z - .1), 2].max())
        self.squeeze = Vector((.0730, y, chest + .080)), Vector((.0730, sh.y - .02, sh.z + math.sqrt(self.reach('l', .985) ** 2 - (sh.x - .0730) ** 2)))

    def pose_squeezepress(self, p):
        self._bench_body()
        self.shrug(back=4, lean=-90)
        at = self.squeeze[1].lerp(self.squeeze[0], p)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * at.x, at.y, at.z)), Y, Vector((-sx * .10, 0, 1)), Vector((sx * .72, -.70, -.35)), .5)
            m = Matrix.Rotation(rad(90), 4, 'Z')
            m.translation = Vector((sx * at.x, at.y, at.z))
            self.moving['bell_' + s].matrix_world = m

    # --- y raise ---------------------------------------------------------------------------------------

    def build_yraise(self):
        for s in 'lr':
            self.dumbbell(s, .62)
        self._prone_bench()

    def pose_yraise(self, p):
        self._prone_body(0)
        lean = rad(50)
        self.shrug(up=22 * soft(p), lean=50)
        body = Vector((0, -math.sin(lean), math.cos(lean)))         # toward the head
        for s, sx in (('l', 1), ('r', -1)):
            d = swing((sx * .06, -.10, -1), (sx * .56, body.y, body.z + .04), p)
            e = swing((sx * .02, -.18, -1), (sx * .50, body.y, body.z + .06), p)
            self.arm(s, d, e, e.cross(X) + Vector((-sx * .25, 0, 0)))

    # --- upright row -----------------------------------------------------------------------------------

    def build_dbuprightrow(self):
        self.UPRIGHT_GRIP = .150
        self._upright_path()
        for s in 'lr':
            self.dumbbell(s, .80)

    def pose_dbuprightrow(self, p):
        self._upright_body(p)
        z = self.upright_z[0] + (self.upright_z[1] - self.upright_z[0]) * p
        for s, sx in (('l', 1), ('r', -1)):
            at = Vector((sx * (.160 + .085 * p), self.upright_y - .060, z - .012))
            tip = rad(12 * (1 - p))
            axis = Vector((-sx * math.cos(tip), -math.sin(tip), 0))
            self.hold(s, at, axis, -Z, Vector((sx * 1, .45 - .25 * p, .10 + .35 * p)), .9)
            m = Matrix.Rotation(math.atan2(axis.y, axis.x), 4, 'Z')
            m.translation = at
            self.moving['bell_' + s].matrix_world = m

    # --- cross-body hammer curl ------------------------------------------------------------------------

    def build_crosshammer(self):
        self.build_curl()

    def pose_crosshammer(self, p):
        self._stand(1)
        self.shrug(back=4)
        q, turn = rad(30 + 94 * p), rad(-12 + 60 * soft((p - .12) / .75))  # the forearm swings in front of the body on the way up
        ahead = Vector((-math.sin(turn), -math.cos(turn), 0))
        self.arm('l', Vector((.20 - .04 * p, -.16 - .34 * soft(p * 1.4), -1)), ahead * math.sin(q) - Z * math.cos(q), ahead * math.cos(q) + Z * math.sin(q))
        q = rad(12)                                                 # the other arm waits
        self.arm('r', Vector((-.20, -.06, -1)), Vector((-.21, -math.sin(q), -math.cos(q))), Vector((0, -math.cos(q), math.sin(q))))

    # --- zottman curl ----------------------------------------------------------------------------------

    def build_zottman(self):
        self.build_curl()

    def pose_zottman(self, w):
        """Up with the palms up, down with the palms down: w goes round once in even time."""
        up = soft((w - .02) / .25) if w < .35 else 1 - soft((w - .42) / .42)
        over = soft((w - .22) / .22) if w < .6 else 1 - soft((w - .80) / .20)
        self._stand(1)
        self.shrug(back=5)
        q = rad(25 + 107 * up)
        thumb = Vector((0, -math.cos(q), math.sin(q)))
        for s, sx in (('l', 1), ('r', -1)):
            e = Vector((sx * (.22 - .12 * up), -math.sin(q), -math.cos(q)))
            self.arm(s, Vector((sx * .17, -.16, -1)), e, X * sx * math.cos(math.pi * over) + thumb * math.sin(math.pi * over))

    # --- reverse curl ----------------------------------------------------------------------------------

    def build_dbreversecurl(self):
        self.build_curl()

    def pose_dbreversecurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        q = rad(32 + 86 * p)
        for s, sx in (('l', 1), ('r', -1)):
            self.arm_to(s, .245, Vector((sx * .13, -.21, -1)), Vector((0, -math.sin(q), -math.cos(q))), X * -sx, True)

    # --- wrist curl ------------------------------------------------------------------------------------

    def pose_dbwrist(self, p):
        self._one_wrist(True, -48 + 88 * p)

    # --- reverse wrist curl ----------------------------------------------------------------------------

    def build_reversewrist(self):
        self.build_dbwrist()

    def pose_reversewrist(self, p):
        self._one_wrist(False, -48 + 84 * p)

    # --- renegade row ----------------------------------------------------------------------------------

    def build_renegade(self):
        self.build_pushup()
        for s in 'lr':
            self.dumbbell(s, .92)
        self.bell_z = .010 + .072 * .92
        lo, hi = 60.0, 95.0
        for _ in range(16):
            mid = (lo + hi) / 2
            self._renegade_body(mid, 0)
            far = self.head('upperarm_r').z - self.bell_z
            lo, hi = (mid, hi) if far > self.reach('r', .990) else (lo, mid)
        self.lean_up = lo
        self.bell_y = self.head('upperarm_r').y - .010

    def _renegade_body(self, lean, p):
        self._plank(lean)
        for s, sx in (('l', 1), ('r', -1)):                         # feet wide, so that the hips stay level
            self.leg(s, self.ankle + X * sx * .235, Vector((sx * .10, -.2, -1)), self.TIPTOE)
        self.shrug(back=-5, lean=lean)
        self.turn('clavicle_l', Matrix.Rotation(rad(lean), 3, 'X') @ Z, 22 * soft(p))

    def pose_renegade(self, p):
        self._renegade_body(self.lean_up, p)
        up = Matrix.Rotation(rad(90), 4, 'Z')
        for s, sx in (('l', 1), ('r', -1)):
            at = Vector((sx * .215, self.bell_y, self.bell_z))
            if s == 'l':
                sh = self.head('upperarm_l')
                low = (at + Z * .07 - sh).normalized()
                d = self.bend(s, low, (.30, .95, .16), p)
                self.arm(s, d, Vector((low.x + .06 * p, low.y - .10 * p, low.z)), -Y)
                continue
            self.hold(s, at, -Y, -Z, Vector((sx * .5, 1, 0)), .9)
            m = up.copy()
            m.translation = at
            self.moving['bell_' + s].matrix_world = m

    # --- single-leg calf raise -------------------------------------------------------------------------

    def build_onecalf(self):
        self.build_bodycalf()
        self.dumbbell('l', .86)

    def pose_onecalf(self, p):
        """On the left foot. The other one hangs behind it."""
        tip = -15 + 54 * p
        self.reset()
        b = self.rig.data.bones
        ankle = Vector((.030, 0, self.STEP)) + self.over_ball(tip)
        reach, y = (b['thigh_l'].length + b['calf_l'].length) * .9975, .085
        hip = Vector((-.010, y, 0))
        hip.z = ankle.z + math.sqrt(reach ** 2 - (y - ankle.y) ** 2 - (hip.x + b['thigh_l'].head_local.x - ankle.x) ** 2)
        self.trunk(hip, 2)
        self.leg('l', ankle, Vector((.05, -1, 0)), tip, 4)
        self.bend_toes('l', -tip)
        self.leg('r', hip + Vector((-.085, .250, -.690)), Vector((-.10, -1, 0)), 46, 2)
        self.shrug(up=2)
        self.arm('l', Vector((.20, .02, -1)), Vector((.13, -.06, -1)), -Y)
        self.hold('r', Vector((-self.rail.x, *self.rail.yz)), X, Vector((0, -1, .1)), Vector((-.45, .30, -1)), .85)

    # --- hip thrust ------------------------------------------------------------------------------------

    def build_dbthrust(self):
        self.dumbbell('l', 1.12)
        self._thrust_bench()

    def pose_dbthrust(self, p):
        """One dumbbell lies across the hips, a hand on each end keeps it there."""
        self._thrust_body(p)
        r = .072 * 1.12
        at = self._on_hips(r)
        self.moving['bell_l'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.cup(s, at + Vector((sx * (.076 + .082 * 1.12 + .018), .004, .012)), X * -sx, Vector((0, -1, -.10)), Vector((sx * 1, .35, -.30)), self.loose)

    # --- curtsy lunge ----------------------------------------------------------------------------------

    def build_curtsy(self):
        self.build_lunge()

    def pose_curtsy(self, p):
        """The right foot steps back and across behind the left one, the hips stay square."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        go, sink = soft(p / .52), soft((p - .14) / .86)
        tip = 56 * soft(p / .55)
        back = self._on_toes(tip) + Vector((-.110 + .330 * go, .60 * go, .055 * math.sin(math.pi * go) ** 1.2))
        front = Vector((.110, 0, z0))
        x, y = .055 * soft((p - .15) / .85), .215 * soft((p - .20) / .80)
        high, low = z0 + (a + c) * .9965, z0 + a * .985 + c * .10
        z, far = high + (low - high) * sink, (a + c) * .9965
        for q, hx in ((front, b['thigh_l'].head_local.x), (back, -b['thigh_l'].head_local.x)):
            z = min(z, q.z + math.sqrt(max(far * far - (x + hx - q.x) ** 2 - (y - q.y) ** 2, .01)))
        lean = 2 + 14 * sink
        self.trunk((x, y, z), lean)
        self.turn('head', X, -.6 * lean)
        self.leg('l', front, Vector((.10, -1, 0)), 0, 8)
        self.leg('r', back, Vector((-.10 + .25 * go, -1, -.30)), tip, 2 - 10 * go)
        self._bells_down()

    # --- lateral lunge ---------------------------------------------------------------------------------

    def build_laterallunge(self):
        for s in 'lr':
            self.dumbbell(s, .86)

    def pose_laterallunge(self, p):
        """A wide step to the left. The hips go back and down over that foot, the right leg stays straight."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z
        half, far = b['thigh_l'].head_local.x, (a + c) * .9965
        right = Vector((-.110, 0, z0))
        go = soft((p - .16) / .84)
        y = .012 + .215 * go
        end = z0 + a * math.cos(rad(24)) + c * math.cos(rad(79))   # the bent thigh is almost level at the end
        reach = math.sqrt(far * far - (end - z0) ** 2 - .227 ** 2)
        x = (right.x + half + reach) * go
        z = z0 + math.sqrt(far * far - y * y - (x - half - right.x) ** 2)
        z -= .075 * math.sin(math.pi * min(go * 1.5, 1)) ** 2       # the standing knee gives until the other foot is down
        lean = 2 + 38 * go
        self.trunk((x, y, z), lean)
        self.turn('neck_01', X, -.20 * lean)
        self.turn('head', X, -.26 * lean)
        self.leg('r', right, Vector((-.06, -1, 0)), 0, 6)
        out = soft(p / .50)
        left = Vector((.110 + (reach + 2 * half - .110 - .110 + .030) * out, 0, z0 + .050 * math.sin(math.pi * out) ** 1.2))
        hip = self.head('thigh_l')
        left.z = max(left.z, hip.z - math.sqrt(max(far * far - (hip.x - left.x) ** 2 - (hip.y - left.y) ** 2, .01)))
        self.leg('l', left, Vector((.16, -1, 0)), 0, 10)
        for s, sx in (('l', 1), ('r', -1)):
            wide = soft(p / .28)                                    # the left dumbbell goes round the outside of the thigh
            self.arm(s, Vector((sx * (.20 + (.24 * wide if s == 'l' else .05 * go)), .03 - (.26 * go if s == 'l' else .20 * wide), -1)),
                     Vector((sx * (.12 + (.14 * wide - .09 * go if s == 'l' else .05 * go)), -.07 - (.30 * go if s == 'l' else .24 * wide), -1)), -Y)

    # --- side bend -------------------------------------------------------------------------------------

    def build_sidebend(self):
        self.dumbbell('l', 1.06)

    def pose_sidebend(self, p):
        """The dumbbell pulls to the left, the right side of the belly brings the body back up. The hips stay."""
        self.reset()
        self.trunk(self.legs(4, 4, .130, 10) + X * -.018 * p, 1)
        for n, a in (('pelvis', 2), ('spine_01', 9), ('spine_02', 12), ('spine_03', 9), ('neck_01', 1), ('head', -2)):
            self.turn(n, Y, a * p)
        self.feet((.130, 0), 10)
        self.arm('l', Vector((.17 - .05 * p, .02, -1)), Vector((.08 - .03 * p, -.05, -1)), -Y)
        self._hands_behind_head('r')

    # --- suitcase carry --------------------------------------------------------------------------------

    def build_carrysuit(self):
        self.dumbbell('l', 1.16)
        self._lane(self._walked(.255), -.78, .56)

    def pose_carrysuit(self, p):
        """One weight on one side: the trunk stays upright, the free arm swings with the opposite leg."""
        w = self._walk(p, .255)
        self.shrug(back=4, lean=2)
        self.arm('l', Vector((.25, .02, -1)), Vector((.15, -.04, -1)), -Y)
        a = rad(17 * math.cos(2 * math.pi * w) + 2)                 # it goes forward together with the left leg
        b = a + rad(16 + 5 * math.cos(2 * math.pi * w))
        self.arm('r', Vector((-.20, -math.sin(a), -math.cos(a))), Vector((-.06, -math.sin(b), -math.cos(b))), Vector((.4, -1, 0)), False)
        self.fingers('r', self.loose)
