# SPDX-License-Identifier: GPL-3.0-or-later
"""Machines. A lever turns around a joint of the figure, as on the real ones, so hands, shins and pads stay together
without any correction. Sleds travel on a straight rail."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, rad, soft

EXERCISES = {
    'legpress': dict(id='leg-press', name='Leg press', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=108, el=11, at=(0, -.30, .70), dist=9.4, lens=88),
    'legextension': dict(id='leg-extension', name='Leg extension', equipment='Machine', working=['quads'], helping=[],
        beats=UP_FIRST, az=58, el=11, at=(0, -.10, .72), dist=8.8, lens=92),
    'legcurl': dict(id='seated-leg-curl', name='Seated leg curl', equipment='Machine', working=['hamstrings'], helping=['calves'],
        beats=UP_FIRST, az=70, el=6, at=(0, -.10, .72), dist=8.8, lens=92),
    'calfraise': dict(id='standing-calf-raise', name='Standing calf raise', equipment='Machine', working=['calves'], helping=[],
        beats=UP_FIRST, az=122, el=8, at=(0, -.10, 1.02), dist=9.4, lens=88),
    'chestpress': dict(id='machine-chest-press', name='Chest press', equipment='Machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=UP_FIRST, az=42, el=12, at=(0, -.12, .8), dist=9.2, lens=90),
    'machinefly': dict(id='machine-fly', name='Fly', equipment='Machine', working=['chest'], helping=['front delts'],
        beats=UP_FIRST, az=34, el=12, at=(0, -.05, .82), dist=9.0, lens=90),
    'reardelt': dict(id='machine-reverse-fly', name='Reverse fly', equipment='Machine', working=['rear delts'], helping=['upper back'],
        beats=UP_FIRST, az=142, el=15, at=(0, -.1, .82), dist=9.0, lens=90),
    'shoulderpress': dict(id='machine-shoulder-press', name='Shoulder press', equipment='Machine', working=['front delts'], helping=['triceps'],
        beats=UP_FIRST, az=38, el=10, at=(0, .02, .98), dist=10.4, lens=90),
    'machinerow': dict(id='machine-row', name='Seated row', equipment='Machine', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=126, el=13, at=(0, -.24, .86), dist=9.4, lens=88),
    'chestrow': dict(id='chest-supported-row', name='Chest-supported row', equipment='Machine', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=128, el=14, at=(0, -.2, .85), dist=9.0, lens=90),
    'assistedpullup': dict(id='assisted-pull-up', name='Assisted pull-up', equipment='Machine', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=146, el=6, at=(0, .05, 1.28), dist=11.4, lens=92),
    'hacksquat': dict(id='hack-squat', name='Hack squat', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=58, el=10, at=(0, -.05, .9), dist=9.6, lens=85),
    'lyinglegcurl': dict(id='lying-leg-curl', name='Lying leg curl', equipment='Machine', working=['hamstrings'], helping=['calves'],
        beats=UP_FIRST, az=122, el=20, at=(0, -.12, .66), dist=10.4, lens=90),
    'abduction': dict(id='hip-abduction', name='Hip abduction', equipment='Machine', working=['outer hips'], helping=['glutes'],
        beats=UP_FIRST, az=34, el=17, at=(0, .02, .74), dist=9.2, lens=90),
    'adduction': dict(id='hip-adduction', name='Hip adduction', equipment='Machine', working=['inner thighs'], helping=[],
        beats=UP_FIRST, az=30, el=17, at=(0, .02, .74), dist=9.2, lens=90),
    'seatedcalf': dict(id='seated-calf-raise', name='Seated calf raise', equipment='Machine', working=['calves'], helping=[],
        beats=UP_FIRST, az=112, el=13, at=(0, -.3, .62), dist=8.6, lens=92),
}


class Machines:
    # --- shared -------------------------------------------------------------------------------------

    def _recline(self, bench, seat, chin=0.0):
        """Sit with the back on a pad that stands `bench` degrees from level, the chin lowered by `chin`."""
        self.BENCH, self.seat = bench, seat
        self.reset()
        self.trunk((0, 0, seat), -(90 - bench))
        low, chest, neck, head = self.fit['lie']
        self.turn('spine_01', X, low)
        self.turn('spine_03', X, chest)
        self.turn('neck_01', X, neck + chin / 2)
        self.turn('head', X, head + chin / 2)
        self.shrug(back=10, lean=-(90 - bench))

    def _behind(self, up, off=0.0):
        """A point behind the back: `up` along the trunk from the hips, `off` below the surface of the pad."""
        g = rad(self.BENCH)
        u, n = Vector((0, math.cos(g), math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))
        return n * (self.back - off) + u * (Vector((0, 0, self.seat)).dot(u) + up)

    def back_pad(self, lo, hi, parent=None, wide=.30):
        co = self.torso()
        g = rad(self.BENCH)
        n = Vector((0, -math.sin(g), math.cos(g)))
        up = co @ np.array((0, math.cos(g), math.sin(g))) - self.seat * math.sin(g)
        self.back = float((co[(abs(co[:, 0]) < .13) & (up > .10) & (up < .60)] @ np.array(n)).min()) + .006
        self.box('Back pad', (wide, hi - lo, .075), self._behind((lo + hi) / 2, .0375), 'pad', self.BENCH, parent, bevel=.026)
        self.box('Back rail', (.06, hi - lo - .14, .05), self._behind((lo + hi) / 2, .10), 'frame', self.BENCH, parent, bevel=.008)

    def seat_pad(self, y0, y1, wide=.36):
        """Under the hips and thighs, as high as the skin allows."""
        co = self.torso()
        on = (abs(co[:, 0]) < .2) & (co[:, 1] > y0 + .06) & (co[:, 1] < y1)
        self.seat_top = top = float(co[on, 2].min()) + .012
        self.box('Seat pad', (wide, y1 - y0, .075), (0, (y0 + y1) / 2, top - .0375), 'pad', bevel=.026)
        self.rod('Seat post', (0, (y0 + y1) / 2 + .03, .04), (0, (y0 + y1) / 2 + .03, top - .07), .036, 'frame', bevel=.004)
        return top

    def base(self, y0, y1, *crosses):
        self.box('Floor rail', (.08, y1 - y0, .055), (0, (y0 + y1) / 2, .0275), 'frame', bevel=.01)
        for i, (y, wide, *posts) in enumerate(crosses):
            self.cross(f'Floor cross {i}', y, wide, *posts)

    def cross(self, name, y, wide, posts=False):
        """A rail across the floor. Where the shoes stand it runs behind the heels, and with `posts` two side rails lead to those."""
        a, floor = self.head('foot_l'), self.rig.data.bones['foot_l'].head_local.z
        shoe = a.z < floor + .03 and a.x - .055 < wide / 2 and a.y - .245 < y < a.y + .125
        at = a.y + .130 if shoe else y
        self.box(name, (wide, .08, .05), (0, at, .025), 'frame', bevel=.01)
        if shoe and posts:
            for sx in (-1, 1):
                self.box(f'{name} side {sx}', (.07, at - y + .08, .05), (sx * (wide / 2 - .035), (at + y) / 2, .025), 'frame', bevel=.01)

    def side_grips(self, y, z, x=.265, tilt=0):
        """Handles beside the seat, their front end raised by `tilt` degrees."""
        self.grips, d = Vector((x, y, z)), Vector((0, -math.cos(rad(tilt)), math.sin(rad(tilt))))
        self.grip_axis = d
        for sx in (-1, 1):
            c = Vector((sx * x, y, z))
            self.rod(f'Side grip {sx}', c + d * .068, c - d * .068, .0165, 'rubber', bevel=.002)
            self.rod(f'Side grip arm {sx}', c - d * .058, (sx * .10, y + .055, z - .09), .011, 'steel', seg=12)

    def hold_on(self):
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.grips.x, self.grips.y, self.grips.z)), self.grip_axis, -Z, Vector((sx * .5, 1, .1)), .8)

    def discs(self, parent, x, y, z, r=.18):
        """Weight plates on a peg on both sides."""
        for sx in (-1, 1):
            self.rod(f'Peg {sx}', (sx * (x - .06), y, z), (sx * (x + .13), y, z), .022, 'steel', parent, bevel=.003)
            for i in range(2):
                self.rubber_disc(f'Plate {sx}{i}', sx * (x + .048 * i), sx * (x + .044 + .048 * i), r, parent)

                for o, _ in self.gear[-2:]:
                    o.location = (0, y, z)

    # --- leg press ----------------------------------------------------------------------------------

    RAIL = 45                       # degrees the sled climbs

    def _sled_body(self):
        self._recline(30, .40, 16)

    def build_legpress(self):
        self._sled_body()
        self.back_pad(.02, .82, wide=.34)
        g = rad(self.RAIL)
        self.along, self.over = Vector((0, -math.cos(g), math.sin(g))), Vector((0, math.sin(g), math.cos(g)))
        self.hold_at = Vector((0, .06, .335))
        self.side_grips(self.hold_at.y, self.hold_at.z, .29, 48)
        b = self.rig.data.bones
        a, c = b['thigh_l'].length, b['calf_l'].length
        far = lambda flex: math.sqrt(a * a + c * c + 2 * a * c * math.cos(rad(flex)))
        self.sled_d = (far(12), far(98))
        self.sole = b['foot_l'].head_local.z
        # Everything on the sled is built where it stands with long legs.
        sled = self.empty('sled')
        o = self._ankles(0) + self.along * (self.sole + .002) - self.over * -.04
        tilt = -(90 - self.RAIL) - 90
        self.box('Foot plate', (.62, .42, .032), o + self.along * .016, 'frame', tilt, sled, bevel=.010)
        self.box('Foot grip', (.56, .36, .006), o - self.along * .001, 'rubber', tilt, sled, bevel=.002)
        back = o + self.along * .11
        self.box('Sled', (.70, .16, .12), back - self.along * .02, 'frame', tilt, sled, bevel=.02)
        self.discs(sled, .42, back.y, back.z, .17)
        low = o + self.over * -.30
        for sx in (-1, 1):
            a0, a1 = low - self.along * .74, low + self.along * .34
            self.rod(f'Rail {sx}', Vector((sx * .30, a0.y, a0.z)), Vector((sx * .30, a1.y, a1.z)), .026, 'steel', bevel=.004)
            self.box(f'Slide {sx}', (.075, .26, .085), Vector((sx * .30, low.y, low.z)) + self.along * .10, 'frame', tilt + 90, sled, bevel=.012)
            self.box(f'Slide arm {sx}', (.05, .05, .28), Vector((sx * .30, low.y, low.z)) + self.along * .11 + self.over * .14, 'frame', tilt + 180, sled, bevel=.008)
            self.box(f'Post {sx}', (.06, .06, a1.z), (sx * .30, a1.y + .01, a1.z / 2), 'frame', bevel=.008)
            self.box(f'Floor side {sx}', (.06, .62 - a1.y, .055), (sx * .30, (a1.y + .62) / 2, .0275), 'frame', bevel=.01)
        self.box('Floor front', (.66, .07, .055), (0, a1.y, .0275), 'frame', bevel=.01)
        self.box('Floor back', (.66, .07, .055), (0, .60, .0275), 'frame', bevel=.01)
        self.box('Rail end', (.66, .06, .06), (0, a1.y, a1.z), 'frame', bevel=.01)
        hip = self._behind(.10, .12)
        self.box('Seat post', (.10, .10, hip.z), (0, hip.y, hip.z / 2), 'frame', bevel=.01)
        top = self._behind(.66, .12)
        self.box('Back post', (.08, .08, top.z), (0, top.y, top.z / 2), 'frame', bevel=.01)
        co = self.torso()
        s0 = co[(abs(co[:, 0]) < .2) & (co[:, 1] > -.16) & (co[:, 1] < .02), 2].min()
        self.box('Seat pad', (.36, .26, .07), (0, -.06, float(s0) - .008), 'pad', 14, bevel=.026)

    def _ankles(self, p):
        d = self.sled_d[0] + (self.sled_d[1] - self.sled_d[0]) * p
        o = -.05                                                    # the feet stand a little below the line of the hips
        return self.head('thigh_l') * 1 + self.along * math.sqrt(d * d - o * o) + self.over * o - X * self.head('thigh_l').x

    def pose_legpress(self, p):
        self._sled_body()
        at = self._ankles(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, at + X * sx * .150, Vector((sx * .22, 0, 0)) + self.over, -(90 + self.RAIL))
        self.moving['sled'].matrix_world = Matrix.Translation(at - self._ankles(0))
        self.hold_on()

    # --- leg extension and seated leg curl ----------------------------------------------------------

    def _knee_body(self, bench):
        self._recline(bench, .60, 18)
        self.knees = {}
        for s, sx in (('l', 1), ('r', -1)):
            self.knees[s] = self.head(f'thigh_{s}') + Vector((sx * .04, -1, .03)).normalized() * self.pb(f'thigh_{s}').bone.length

    def _shins(self, swing):
        """Lower legs `swing` degrees forward of hanging straight down, feet in line with them."""
        for s in 'lr':
            self._shin_at(s, swing)
        k = self.knees['l']
        self.moving['lever'].matrix_world = Matrix.Translation((0, k.y, k.z)) @ Matrix.Rotation(rad(-swing), 4, 'X')

    def _shin_at(self, s, swing):
        d = Vector((0, -math.sin(rad(swing)), -math.cos(rad(swing))))
        self.leg(s, self.knees[s] + d * self.pb(f'calf_{s}').bone.length * .999, Vector((0, -.5 * math.cos(rad(swing)), 1)), 8 - swing)

    def _knee_machine(self, bench, down, off):
        """Seat, back and a lever around the knees. The roller sits `down` along the shin and `off` in front of it."""
        self._knee_body(bench)
        root = self.empty('lever')
        self._shins(10)
        self.back_pad(.05, .74)
        knee = self.knees['l']
        top = self.seat_pad(knee.y + .10, .08, .38)
        for sx in (-1, 1):
            self.rod(f'Pivot {sx}', (sx * .225, 0, 0), (sx * .285, 0, 0), .055, 'steel', root, bevel=.006)
            self.rod(f'Pivot cap {sx}', (sx * .328, 0, 0), (sx * .342, 0, 0), .030, 'accent', root, bevel=.004)
            self.box(f'Lever arm {sx}', (.030, .045, down + .02), (sx * .25, 0, -down / 2), 'frame', parent=root, bevel=.008)
            self.box(f'Lever foot {sx}', (.030, abs(off) + .03, .040), (sx * .25, -off / 2, -down), 'frame', parent=root, bevel=.008)
            self.box(f'Knee arm {sx}', (.045, .05, .05), (sx * .305, knee.y, knee.z), 'frame', bevel=.008)
            self.box(f'Knee post {sx}', (.045, .055, knee.z), (sx * .305, knee.y + .045, knee.z / 2), 'frame', bevel=.008)
        self.rod('Roller', (-.215, -off, -down), (.215, -off, -down), .055, 'pad', root, bevel=.018)
        self.rod('Roller axle', (-.25, -off, -down), (.25, -off, -down), .012, 'steel', root)
        self.side_grips(-.10, top + .025)
        self.tower('m', 0, .46, 180, 1.36)
        post = self._behind(.40, .12)
        self.box('Back arm', (.06, .46 - post.y, .06), (0, (.46 + post.y) / 2, post.z), 'frame', bevel=.008)
        self.base(knee.y - .02, .46, (knee.y + .075, .68))

    # --- leg extension ------------------------------------------------------------------------------

    def build_legextension(self):
        self._knee_machine(78, .335, .098)

    def pose_legextension(self, p):
        self._knee_body(78)
        self._shins(-8 + 92 * p)
        self.hold_on()
        self.lift('m', .36 * p)

    # --- seated leg curl ----------------------------------------------------------------------------

    def build_legcurl(self):
        self._knee_machine(72, .365, -.098)
        co = self.torso()
        y = self.knees['l'].y + .13
        z = float(co[(abs(co[:, 1] - y) < .03) & (abs(abs(co[:, 0]) - .12) < .06), 2].max()) + .050
        self.rod('Thigh roller', (-.215, y, z), (.215, y, z), .055, 'pad', bevel=.018)
        for sx in (-1, 1):
            self.rod(f'Thigh axle {sx}', (sx * .20, y, z), (sx * .235, y, z), .012, 'steel')
            self.box(f'Thigh arm {sx}', (.028, .045, z - self.seat_top + .16), (sx * .235, y, (z + self.seat_top) / 2 - .06), 'frame', bevel=.008)

    def pose_legcurl(self, p):
        self._knee_body(72)
        self._shins(74 - 92 * p)
        self.hold_on()
        self.lift('m', .36 * p)

    # --- standing calf raise ------------------------------------------------------------------------

    STEP = .15

    def over_ball(self, tip, flat=0.0):
        """The ankle of a foot whose toes lie on a surface tipped by `flat` degrees and whose heel is `tip` above it, seen from the ball of the foot."""
        b = self.rig.data.bones
        ball = b['ball_l'].head_local
        foot = b['foot_l'].head_local - ball
        low = Vector((0, ball.y + .118 - b['foot_l'].head_local.y, ball.z))
        return Matrix.Rotation(rad(flat), 3, 'X') @ (low + Matrix.Rotation(rad(tip), 3, 'X') @ Vector((0, foot.y, foot.z)))

    def _calf_body(self, tip):
        self.reset()
        b = self.rig.data.bones
        ball = Vector((0, 0, self.STEP))
        ankle = ball + self.over_ball(tip)
        reach = (b['thigh_l'].length + b['calf_l'].length) * .9975
        y = ball.y + .085
        side = .115 - b['thigh_l'].head_local.x
        self.trunk((0, y, ankle.z + math.sqrt(reach ** 2 - (y - ankle.y) ** 2 - side ** 2)), 2)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .115, Vector((sx * .05, -1, 0)), tip, 4)
            self.bend_toes(s, -tip)
        self.shrug(up=2)

    def build_calfraise(self):
        self._calf_body(-15)
        self.box('Step', (.56, .30, .05), (0, -.115, self.STEP - .028), 'rubber', bevel=.012)
        self.box('Step box', (.50, .24, self.STEP - .05), (0, -.12, (self.STEP - .05) / 2), 'frame', bevel=.01)
        yoke = self.empty('yoke')
        self.yoke0 = self.head('upperarm_l').z
        co = self.torso()
        sh = self.head('upperarm_l')
        self.tower('m', 0, -.66, 0, 1.92)
        self.base(-.66, -.10)
        for sx in (-1, 1):
            on = (abs(co[:, 0] - sx * .130) < .045) & (abs(co[:, 1] - sh.y) < .06)
            top = float(co[on, 2].max())
            self.box(f'Shoulder pad {sx}', (.115, .27, .075), (sx * .135, sh.y - .035, top + .031), 'pad', parent=yoke, bevel=.026)
            self.box(f'Shoulder bar {sx}', (.05, .62 + sh.y, .05), (sx * .135, (sh.y - .62) / 2, top + .088), 'frame', parent=yoke, bevel=.01)
            self.rod(f'Yoke grip {sx}', (sx * .235, sh.y - .26, top + .005), (sx * .235, sh.y - .10, top + .005), .0165, 'rubber', yoke, bevel=.002)
            self.rod(f'Yoke arm {sx}', (sx * .235, sh.y - .25, top + .005), (sx * .135, sh.y - .25, top + .088), .012, 'steel', yoke, seg=12)
        self.box('Yoke cross', (.34, .06, .09), (0, -.585, top + .088), 'frame', parent=yoke, bevel=.012)
        self.yoke_grip = Vector((.235, sh.y - .18, top + .005))

    def pose_calfraise(self, p):
        self._calf_body(-15 + 54 * p)
        up = Z * (self.head('upperarm_l').z - self.yoke0)
        self.moving['yoke'].matrix_world = Matrix.Translation(up)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.yoke_grip.x, self.yoke_grip.y, self.yoke_grip.z)) + up, Y, Z, Vector((sx * .55, .1, -1)), .8)
        self.lift('m', up.z)

    # --- used by several of the following --------------------------------------------------------------

    def _spread(self, a):
        """Leaning back in the seat, each leg turned out by `a` degrees."""
        self._recline(76, .56, 8)
        b = self.rig.data.bones
        for s, sx in (('l', 1), ('r', -1)):
            q = rad(a)
            way = Vector((sx * math.sin(q), -math.cos(q), 0))
            knee = self.head(f'thigh_{s}') + (way + Z * .06).normalized() * b['thigh_l'].length
            ankle = knee + (way * .16 - Z).normalized() * b['calf_l'].length
            self.leg(s, ankle, way + Z * .4, -4, a)

    def _spread_machine(self, side):
        """side 1: pads outside the knees, -1: between them."""
        self._spread(self.SPREAD[0])
        self.back_pad(.04, .80)
        top = self.seat_pad(-.20, .13, .34)
        b, co = self.rig.data.bones, self.torso()
        a = rad(self.SPREAD[0])
        hip = self.head('thigh_l')
        v = co - np.array(hip)
        along, out = v @ np.array((math.sin(a), -math.cos(a), 0)), v @ np.array((math.cos(a), math.sin(a), 0))
        at = b['thigh_l'].length - .055                             # the pad is beside the knee
        near = (abs(along - at) < .06) & (abs(out) < .12) & (abs(v[:, 2] - .02) < .05)
        edge = float(out[near].max() if side > 0 else out[near].min()) - side * .004
        sole = self.head('foot_l').z - b['foot_l'].head_local.z
        self.spread_at = hip.copy()
        low = top - .20
        for s, sx in (('l', 1), ('r', -1)):                         # its own frame: Y back along the thigh, X out to the left
            root = self.empty('lever_' + s)
            self.rod('Hub ' + s, (0, 0, low - .035), (0, 0, low + .035), .046, 'steel', root, bevel=.006)
            self.rod('Hub cap ' + s, (0, 0, low - .045), (0, 0, low - .032), .030, 'accent', root, bevel=.004)
            x = sx * (edge + side * .045)
            self.box('Arm ' + s, (.045, at - .06, .045), (0, -(at - .06) / 2, low), 'frame', parent=root, bevel=.008)
            self.box('Arm out ' + s, (abs(x) + .045, .045, .045), (x / 2, -at + .06, low), 'frame', parent=root, bevel=.008)
            self.box('Pad post ' + s, (.034, .045, .02 + hip.z - low), (x + sx * side * .030, -at + .06, (hip.z + low) / 2), 'frame', parent=root, bevel=.008)
            self.box('Knee pad ' + s, (.050, .175, .165), (x - sx * side * .020, -at + .010, hip.z + .015), 'pad', parent=root, bevel=.020)
            foot = -b['thigh_l'].length - .16 * b['calf_l'].length
            self.rod('Foot bar ' + s, (0, -at + .08, low), (0, foot + .13, sole + .02), .016, 'steel', root)
            self.box('Foot rest ' + s, (.12, .27, .018), (0, foot - .055, sole - .010), 'rubber', parent=root, bevel=.006)
            self.rod('Foot beam ' + s, (0, foot + .13, sole + .02), (0, foot + .03, sole - .022), .014, 'steel', root)
        self.side_grips(-.02, top + .03, .275)
        self.tower('m', 0, .50, 180, 1.40)
        post = self._behind(.40, .12)
        self.box('Back arm', (.06, .50 - post.y, .06), (0, (.50 + post.y) / 2, post.z), 'frame', bevel=.008)
        self.box('Hub beam', (.30, .07, .06), (0, 0, low - .075), 'frame', bevel=.01)
        self.base(-.10, .50, (-.08, .46), (.30, .56))

    def _spread_to(self, p):
        a = self.SPREAD[0] + (self.SPREAD[1] - self.SPREAD[0]) * p
        self._spread(a)
        for s, sx in (('l', 1), ('r', -1)):
            self.moving['lever_' + s].matrix_world = Matrix.Translation((sx * self.spread_at.x, self.spread_at.y, 0)) @ Matrix.Rotation(rad(sx * a), 4, 'Z')
        self.hold_on()
        self.lift('m', .24 * p)

    def _fly_levers(self, high):
        """Two arms that hang from pivots right above the shoulders."""
        for s, sx in (('l', 1), ('r', -1)):
            root = self.empty('lever_' + s)
            r, low = self.fly_r, self.fly_z - .085
            self.rod('Lever hub ' + s, (0, 0, high - .035), (0, 0, high + .035), .038, 'steel', root, bevel=.006)
            self.rod('Lever cap ' + s, (0, 0, high + .030), (0, 0, high + .042), .026, 'accent', root, bevel=.004)
            self.box('Lever arm ' + s, (.045, r, .045), (0, -r / 2, high), 'frame', parent=root, bevel=.008)
            self.rod('Lever drop ' + s, (0, -r, high + .02), (0, -r, low), .0150, 'steel', root)
            self.rod('Lever grip ' + s, (0, -r, low), (0, -r, self.fly_z + .085), .0185, 'rubber', root, bevel=.003)
        self.fly_high = high

    def _fly_arms(self, open_, bend, sides='lr'):
        """Upper arms `open_` degrees from straight ahead, elbows bent by a fixed angle, levers in the hands."""
        for s in sides:
            sx = 1 if s == 'l' else -1
            flat = lambda a, z: Vector((sx * math.sin(rad(a)), -math.cos(rad(a)), z)).normalized()
            sh = self.head(f'upperarm_{s}')
            at = self.arm(s, flat(open_, -.12), flat(open_ - bend, -.02), Z, False)
            v = at - sh
            if 'lever_' + s in self.moving:
                self.moving['lever_' + s].matrix_world = Matrix.Translation((sh.x, sh.y, 0)) @ Matrix.Rotation(math.atan2(v.x, -v.y), 4, 'Z')
        return v.xy.length, at.z

    def _facing_pad(self, lean=4):
        """Sit with the chest on a pad."""
        self.reset()
        self.trunk((0, 0, .50), lean)
        self.turn('head', X, -lean)
        self.feet((.27, -.30), 22, .3)

    def chest_pad(self, z, high, y_post):
        co = self.torso()
        front = float(co[(abs(co[:, 0]) < .12) & (abs(co[:, 2] - z) < high / 2), 1].min())
        self.chest_y = front
        self.box('Chest pad', (.25, .075, high), (0, front - .0315, z), 'pad', bevel=.026)
        self.box('Chest arm', (.06, front - .06 - y_post, .06), (0, (front - .06 + y_post) / 2, z), 'frame', bevel=.008)

    ROW_X, ROW_SIDE = .255, .435
    SWIVEL = (.06, .40)             # tilt of the handles: its middle in radians, and how much of the lever's tilt they share

    def _low_levers(self, a, b, across=False):
        """Upright levers on both sides whose grips travel from a to b. The grips stand up, or lie `across`."""
        # The levers turn low beside the feet, as far from the first as from the last place of the hand: so the grips
        # lean forward with the long arm and back with the bent one, and the wrists stay straight.
        low = .16
        py = ((b.y ** 2 - a.y ** 2) + (b.z - low) ** 2 - (a.z - low) ** 2) / (2 * (b.y - a.y))
        self.pivot = Vector((0, py, low))
        self.row_a = tuple(math.atan2(py - v.y, v.z - low) for v in (a, b))
        r = self.row_r = (a - self.pivot).length
        for s, sx in (('l', 1), ('r', -1)):
            root, out = self.empty('lever_' + s), sx * (self.ROW_SIDE - self.ROW_X)
            self.rod('Lever hub ' + s, (out - .045, 0, 0), (out + .045, 0, 0), .042, 'steel', root, bevel=.006)
            self.rod('Lever cap ' + s, (out + sx * .040, 0, 0), (out + sx * .052, 0, 0), .028, 'accent', root, bevel=.004)
            top = r + .025 if across else r - .10
            self.box('Lever ' + s, (.040, .055, top), (out, 0, top / 2), 'frame', parent=root, bevel=.008)
            if across:
                self.rod('Lever turn ' + s, (out, 0, r), (-sx * .070, 0, r), .0145, 'steel', root)
                self.rod('Lever grip ' + s, (sx * .070, 0, r), (-sx * .075, 0, r), .0175, 'rubber', root, bevel=.003)
            else:
                self.rod('Lever turn ' + s, (out, 0, r - .115), (0, 0, r - .115), .0165, 'steel', root)
                swivel = self.empty('swivel_' + s)                  # the handle turns on its lower end and stays nearly upright
                self.rod('Lever joint ' + s, (-.022, 0, 0), (.022, 0, 0), .024, 'steel', swivel, bevel=.004)
                self.rod('Lever grip ' + s, (0, 0, .012), (0, 0, .200), .0185, 'rubber', swivel, bevel=.003)
            self.box('Floor side ' + s, (.06, .82, .055), (sx * self.ROW_SIDE, -.21, .0275), 'frame', bevel=.01)
            self.box('Pivot block ' + s, (.05, .12, low - .02), (sx * self.ROW_SIDE, py, low / 2), 'frame', bevel=.01)

    def _lever_at(self, p):
        """Turn the levers. Returns the middle between the grips and the direction of the grips."""
        a = self.row_a[0] + (self.row_a[1] - self.row_a[0]) * p
        up = Vector((0, -math.sin(a), math.cos(a)))
        at = self.pivot + up * self.row_r
        joint = at - up * .115
        for s, sx in (('l', 1), ('r', -1)):
            self.moving['lever_' + s].matrix_world = Matrix.Translation((sx * self.ROW_X, self.pivot.y, self.pivot.z)) @ Matrix.Rotation(a, 4, 'X')
            if 'swivel_' + s in self.moving:
                q = self.SWIVEL[0] + self.SWIVEL[1] * a
                self.moving['swivel_' + s].matrix_world = Matrix.Translation(joint + X * sx * self.ROW_X) @ Matrix.Rotation(q, 4, 'X')
                up = Vector((0, -math.sin(q), math.cos(q)))
                at = joint + up * .115
        return at, up

    def _press_seat(self):
        self._recline(82, .50, 8)
        self.feet((.22, -.44), 12, .5)

    # --- chest press -----------------------------------------------------------------------------------

    def build_chestpress(self):
        self._press_seat()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        self.ROW_X, self.ROW_SIDE = .275, .440
        sh, reach = self.head('upperarm_l'), self.reach('l', .985)
        co = self.torso()
        z = sh.z - .125                                             # the middle of the chest
        front = float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - z) < .05), 1].min())
        self.shrug(back=-14, lean=-8)                               # the shoulders come along at the end
        sh = self.head('upperarm_l')
        far = sh.y - math.sqrt(reach ** 2 - .06 ** 2 - (self.ROW_X - sh.x) ** 2)
        self._low_levers(Vector((0, front - .020, z)), Vector((0, far, sh.z - .06)), across=True)
        self.tower('m', 0, .46, 180, 1.50)
        self.box('Pad post', (.07, .20, .06), (0, .33, .95), 'frame', bevel=.008)
        self.base(-.40, .46, (-.30, 2 * self.ROW_SIDE + .06), (.36, 2 * self.ROW_SIDE + .06))

    def pose_chestpress(self, p):
        self._press_seat()
        self.shrug(back=-14 * soft(p), lean=-8)
        at, _ = self._lever_at(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.ROW_X, X * -sx, -Y, Vector((sx * .80, .45, -.55)), .85)
        self.lift('m', .32 * p)

    # --- fly -------------------------------------------------------------------------------------------

    def build_machinefly(self):
        self._fly_body()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        self.fly_r, self.fly_z = self._fly_arms(90, 22, 'l')
        sh = self.head('upperarm_l')
        high = self.head('head').z + .34
        self.tower('m', 0, .42, 180, high + .10)
        self._fly_levers(high)
        self.box('Beam', (.07, .42 - sh.y + .04, .07), (0, (.42 + sh.y) / 2, high + .10), 'frame', bevel=.01)
        self.box('Beam cross', (2 * sh.x + .10, .07, .06), (0, sh.y, high + .085), 'frame', bevel=.01)
        self.box('Pad post', (.07, .16, .06), (0, .30, .95), 'frame', bevel=.008)
        self.base(-.40, .42, (-.36, .46))

    def _fly_body(self):
        self._recline(84, .50, 8)
        self.feet((.22, -.44), 12, .5)

    def pose_machinefly(self, p):
        self._fly_body()
        self._fly_arms(90 - 93 * p, 22)
        self.lift('m', .40 * p)

    # --- reverse fly -----------------------------------------------------------------------------------

    def build_reardelt(self):
        self._facing_pad()
        self.shrug(back=-4)
        self.fly_r, self.fly_z = self._fly_arms(6, 12, 'l')
        sh = self.head('upperarm_l')
        high = self.head('head').z + .34
        self.seat_pad(-.20, .16, .32)
        self.tower('m', 0, -.62, 0, high + .10)
        self.chest_pad(self.seat + .46 if hasattr(self, 'seat') else .96, .44, -.60)
        self._fly_levers(high)
        self.box('Beam', (.07, .62 + sh.y + .04, .07), (0, (sh.y - .62) / 2, high + .10), 'frame', bevel=.01)
        self.box('Beam cross', (2 * sh.x + .10, .07, .06), (0, sh.y, high + .085), 'frame', bevel=.01)
        self.base(-.62, .20, (.16, .46))

    def pose_reardelt(self, p):
        self._facing_pad()
        self.shrug(back=-4 + 10 * p)
        self._fly_arms(6 + 88 * p, 12)
        self.lift('m', .40 * p)

    # --- shoulder press --------------------------------------------------------------------------------

    SHOULDER_X, SHOULDER_SIDE = .315, .465

    def build_shoulderpress(self):
        self._press_seat()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        sh, reach = self.head('upperarm_l'), self.reach('l', .985)
        a = Vector((0, sh.y - .085, sh.z + .110))
        self._press_seat()
        self.shrug(up=18, lean=-8)
        top = self.head('upperarm_l')
        b = Vector((0, top.y - .010, top.z + math.sqrt(reach ** 2 - .01 ** 2 - (self.SHOULDER_X - top.x) ** 2)))
        # Two levers turn behind the back, as far from the first as from the last place of the hand.
        py = .50
        pz = ((b.z ** 2 - a.z ** 2) + (b.y - py) ** 2 - (a.y - py) ** 2) / (2 * (b.z - a.z))
        self.pivot = Vector((0, py, pz))
        v = [q - self.pivot for q in (a, b)]
        self.press_r, self.press_a = v[0].length, [math.atan2(-q.z, -q.y) for q in v]
        r = self.press_r
        for s, sx in (('l', 1), ('r', -1)):
            root, out = self.empty('lever_' + s), sx * (self.SHOULDER_SIDE - self.SHOULDER_X)
            self.rod('Lever hub ' + s, (out - .050, 0, 0), (out + .050, 0, 0), .045, 'steel', root, bevel=.006)
            self.rod('Lever cap ' + s, (out + sx * .045, 0, 0), (out + sx * .058, 0, 0), .030, 'accent', root, bevel=.004)
            self.box('Lever ' + s, (.040, r + .025, .055), (out, -(r + .025) / 2, 0), 'frame', parent=root, bevel=.008)
            self.rod('Lever turn ' + s, (out, -r, 0), (-sx * .070, -r, 0), .0145, 'steel', root)
            self.rod('Lever grip ' + s, (sx * .070, -r, 0), (-sx * .075, -r, 0), .0175, 'rubber', root, bevel=.003)
            self.box('Lever post ' + s, (.055, .07, pz), (sx * (self.SHOULDER_SIDE - .055), py, pz / 2), 'frame', bevel=.01)
        self.tower('m', 0, .66, 180, 1.62)
        self.box('Post cross', (2 * self.SHOULDER_SIDE - .10, .06, .06), (0, py, pz - .16), 'frame', bevel=.01)
        self.box('Pad post', (.07, .24, .06), (0, .36, .95), 'frame', bevel=.008)
        self.base(-.40, .66, (-.30, .50), (py, 2 * self.SHOULDER_SIDE - .02))

    def pose_shoulderpress(self, p):
        self._press_seat()
        self.shrug(up=18 * p, lean=-8)
        a = self.press_a[0] + (self.press_a[1] - self.press_a[0]) * p
        at = self.pivot + Vector((0, -math.cos(a), -math.sin(a))) * self.press_r
        for s, sx in (('l', 1), ('r', -1)):
            self.moving['lever_' + s].matrix_world = Matrix.Translation((sx * self.SHOULDER_X, self.pivot.y, self.pivot.z)) @ Matrix.Rotation(a, 4, 'X')
            hand = at + X * sx * self.SHOULDER_X
            self.hold(s, hand, X * -sx, Z, Vector((sx * 1, -.25, -.75)).lerp(self.under(s, hand, Z), .5), .5)
        self.lift('m', .34 * p)

    # --- seated row ------------------------------------------------------------------------------------

    GRIP_TILT = 13                  # degrees the upright grips lean on their lever, so that the wrists stay straight

    def swing_arms(self, a, b, x, side, py=None, pz=None, upright=False):
        """Two levers of a machine whose grips travel on an arc from a to b, `x` beside the middle, the levers at `side`.
        One of py and pz says where they turn. The grips lie across, or `upright` along the lever."""
        if py is None:
            py = ((b.y ** 2 - a.y ** 2) + (b.z - pz) ** 2 - (a.z - pz) ** 2) / (2 * (b.y - a.y))
        else:
            pz = ((b.z ** 2 - a.z ** 2) + (b.y - py) ** 2 - (a.y - py) ** 2) / (2 * (b.z - a.z))
        self.pivot, self.arc_x = Vector((0, py, pz)), x
        v = [q - self.pivot for q in (a, b)]
        self.arc = [math.atan2(-q.z, -q.y) for q in v]
        if abs(self.arc[1] - self.arc[0]) > math.pi:                # the short way round
            self.arc[1] += 2 * math.pi if self.arc[1] < self.arc[0] else -2 * math.pi
        r = self.arc_r = v[0].length
        for s, sx in (('l', 1), ('r', -1)):
            root, out = self.empty('lever_' + s), sx * (side - x)
            self.rod('Lever hub ' + s, (out - .050, 0, 0), (out + .050, 0, 0), .045, 'steel', root, bevel=.006)
            self.rod('Lever cap ' + s, (out + sx * .045, 0, 0), (out + sx * .058, 0, 0), .030, 'accent', root, bevel=.004)
            if upright:
                self.box('Lever ' + s, (.040, r - .070, .055), (out, -(r - .070) / 2, 0), 'frame', parent=root, bevel=.008)
                g = Vector((0, math.cos(rad(self.GRIP_TILT)), math.sin(rad(self.GRIP_TILT)))) * .095
                self.rod('Lever turn ' + s, (out, -r + g.y, g.z), (0, -r + g.y, g.z), .0165, 'steel', root)
                self.rod('Lever grip ' + s, Vector((0, -r, 0)) - g, Vector((0, -r, 0)) + g, .0180, 'rubber', root, bevel=.003)
            else:
                self.box('Lever ' + s, (.040, r + .025, .055), (out, -(r + .025) / 2, 0), 'frame', parent=root, bevel=.008)
                self.rod('Lever turn ' + s, (out, -r, 0), (-sx * .070, -r, 0), .0145, 'steel', root)
                self.rod('Lever grip ' + s, (sx * .070, -r, 0), (-sx * .075, -r, 0), .0175, 'rubber', root, bevel=.003)

    def swing_to(self, p):
        """Turn the levers. Returns the middle between the grips."""
        a = self.arc[0] + (self.arc[1] - self.arc[0]) * p
        way = Vector((0, -math.cos(a), -math.sin(a)))
        for s, sx in (('l', 1), ('r', -1)):
            self.moving['lever_' + s].matrix_world = Matrix.Translation((sx * self.arc_x, self.pivot.y, self.pivot.z)) @ Matrix.Rotation(a, 4, 'X')
        return self.pivot + way * self.arc_r

    MROW_X, MROW_SIDE, MROW_HIGH = .230, .395, 1.62

    def build_machinerow(self):
        self._facing_pad()
        self.seat_pad(-.20, .16, .32)
        self.shrug(back=-10, up=2)
        sh, reach = self.head('upperarm_l'), self.reach('l', 1.02)
        low = sh.z - .205                                           # level with the lower chest
        a = Vector((0, sh.y + .02 - math.sqrt(reach ** 2 - (sh.z - low) ** 2 - (self.MROW_X - sh.x) ** 2), low))
        b = Vector((0, sh.y - .070, low + .005))
        self.swing_arms(a, b, self.MROW_X, self.MROW_SIDE, pz=self.MROW_HIGH, upright=True)
        self.tower('m', 0, -.86, 0, self.MROW_HIGH + .02)
        self.chest_pad(.98, .40, -.84)
        q = self.pivot
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, abs(q.y + .86) + .07, .07), (sx * (self.MROW_SIDE - .055), (q.y - .86) / 2, q.z), 'frame', bevel=.01)
        self.box('Arm cross', (2 * self.MROW_SIDE - .05, .07, .07), (0, -.86, q.z + .035), 'frame', bevel=.01)
        self.base(-.86, .20, (.17, .56), (-.86, .56))
        for sx in (-1, 1):                                          # feet on a rest
            self.box(f'Foot rest {sx}', (.13, .24, .020), (sx * .27, -.36, .012), 'rubber', bevel=.006)

    def pose_machinerow(self, p):
        self._facing_pad()
        self.shrug(back=-10 + 27 * soft(p), up=2 - 5 * p)
        at = self.swing_to(p)
        g = self.moving['lever_l'].matrix_world.to_3x3() @ Vector((0, math.cos(rad(self.GRIP_TILT)), math.sin(rad(self.GRIP_TILT))))
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.42 - .05 * p), .25 + .65 * p, -1 + .55 * p))
            self.hold(s, at + X * sx * self.MROW_X, g, -Y, pole, .9)
        self.lift('m', .34 * p)

    # --- chest-supported row ---------------------------------------------------------------------------

    def build_chestrow(self):
        self._facing_pad()
        self.seat_pad(-.20, .16, .32)
        self.shrug(back=-10, up=2)
        sh, reach = self.head('upperarm_l'), self.reach('l', .985)
        self._low_levers(Vector((0, sh.y - .016 - math.sqrt(reach ** 2 - .20 ** 2 - (self.ROW_X - sh.x) ** 2), sh.z - .20)), Vector((0, sh.y - .060, sh.z - .205)))
        self.tower('m', 0, -.78, 0, 1.34)
        self.chest_pad(.98, .40, -.76)
        self.base(-.78, .20, (.17, .92), (-.60, .92))

    def pose_chestrow(self, p):
        self._facing_pad()
        self.shrug(back=-10 + 27 * soft(p), up=2 - 5 * p)
        at, up = self._lever_at(p)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.45 - .05 * p), .25 + .65 * p, -1 + .45 * p))
            self.hold(s, at + X * sx * self.ROW_X, up, -Y, pole, .9)
        self.lift('m', .34 * p)

    # --- assisted pull-up ------------------------------------------------------------------------------

    def build_assistedpullup(self):
        self.build_pullup()
        self.tower('m', 0, -.58, 0, 1.90)
        self.box('Tower beam', (1.32, .06, .06), (0, -.52, .03), 'frame', bevel=.01)
        deck = self.empty('deck')
        self.box('Knee pad', (.46, .40, .075), (0, .13, -.0375), 'pad', parent=deck, bevel=.026)
        self.box('Deck', (.40, .30, .05), (0, .13, -.10), 'frame', parent=deck, bevel=.01)
        self.box('Deck beam', (1.36, .07, .06), (0, .02, -.13), 'frame', parent=deck, bevel=.01)
        for sx in (-1, 1):
            self.box(f'Sleeve {sx}', (.10, .11, .20), (sx * .66, 0, -.13), 'frame', parent=deck, bevel=.012)

    def pose_assistedpullup(self, p):
        self.pose_pullup(p)
        self._on_deck()
        self.lift('m', .50 * (1 - p))

    DECK_Y = -.030                  # where the knees rest: the deck only goes up and down, the hips move over it

    def _on_deck(self):
        """Kneel on the deck, which goes along. Returns how high it is."""
        b = self.rig.data.bones
        for s, sx in (('l', 1), ('r', -1)):
            hip = self.head(f'thigh_{s}')
            knee = Vector((hip.x + sx * .018, self.DECK_Y, 0))
            knee.z = hip.z - math.sqrt(b['thigh_l'].length ** 2 - (knee - hip).xy.length_squared)
            self.leg(s, knee + Vector((0, b['calf_l'].length * .994, .012)), Vector((0, -1, -.8)), 170)
        self.moving['deck'].matrix_world = Matrix.Translation((0, self.DECK_Y, knee.z - .056))
        return knee.z

    # --- hack squat ------------------------------------------------------------------------------------

    HACK = 60                       # the rail, degrees from level

    def _hack_body(self, down):
        g = rad(self.HACK)
        self.slope = Vector((0, math.cos(g), math.sin(g)))
        self._recline(self.HACK, 0)
        # The whole trunk slides along the rail.
        hip = self.hack_hip - self.slope * down
        self.BENCH, self.seat = self.HACK, 0
        self.reset()
        self.trunk(hip, -(90 - self.HACK))
        low, chest, neck, head = self.fit['lie']
        self.turn('spine_01', X, low)
        self.turn('spine_03', X, chest)
        self.turn('neck_01', X, neck + 6)
        self.turn('head', X, head + 6)
        self.shrug(back=8, lean=-(90 - self.HACK))

    def build_hacksquat(self):
        b = self.rig.data.bones
        z0 = b['foot_l'].head_local.z
        self.tread = -24
        self.hack_foot = Vector((0, -.60, .30))
        g = rad(self.HACK)
        slope, front = Vector((0, math.cos(g), math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))
        a, c = b['thigh_l'].length, b['calf_l'].length
        far = lambda flex: math.sqrt(a * a + c * c + 2 * a * c * math.cos(rad(flex)))
        o = .20                                                     # the feet stand this far in front of the line of the hips
        top, low = math.sqrt(far(14) ** 2 - o * o), math.sqrt(far(112) ** 2 - o * o)
        self.hack_hip = self.hack_foot - front * o + slope * top
        self.hack_way = top - low
        self._hack_body(0)
        sled = self.empty('sled')
        co = self.torso()
        n = np.array(front)
        up = (co - np.array(self.hack_hip)) @ np.array(slope)
        back = float((co[(abs(co[:, 0]) < .13) & (up > .10) & (up < .60)] @ n).min()) + .006
        on = lambda u, off: front * (back - off) + slope * (self.hack_hip.dot(slope) + u)
        self.box('Back pad', (.34, .86, .075), on(.36, .0375), 'pad', self.HACK, sled, bevel=.026)
        self.box('Carriage', (.56, .74, .05), on(.34, .105), 'frame', self.HACK, sled, bevel=.012)
        for sx in (-1, 1):
            over = (abs(co[:, 0] - sx * .150) < .035) & (up > .40) & (up < .62)
            t = float(up[over].max())
            self.box(f'Shoulder pad {sx}', (.10, .075, .19), on(t + .046, -.085) + X * sx * .147, 'rubber', self.HACK, sled, bevel=.026)
            self.box(f'Shoulder arm {sx}', (.05, .05, .22), on(t + .110, -.02) + X * sx * .147, 'frame', self.HACK, sled, bevel=.01)
            self.rod(f'Hand grip {sx}', on(.02, -.02) + X * sx * .29, on(.02, -.15) + X * sx * .29, .0165, 'rubber', sled, bevel=.002)
            self.rod(f'Hand grip arm {sx}', on(.02, .10) + X * sx * .27, on(.02, -.02) + X * sx * .29, .012, 'steel', sled, seg=12)
            r1 = on(1.02, .165)
            r0 = r1 - slope * ((r1.z - .06) / slope.z)
            self.rod(f'Rail {sx}', r0 + X * sx * .22, r1 + X * sx * .22, .026, 'steel', bevel=.004)
            self.box(f'Post {sx}', (.06, .06, r1.z), (sx * .22, r1.y + .02, r1.z / 2), 'frame', bevel=.008)
        self.hack_grip = on(.02, -.085)
        self.discs(sled, .425, on(.52, .12).y, on(.52, .12).z, .20)
        plate = self.hack_foot + Matrix.Rotation(rad(self.tread), 3, 'X') @ Vector((0, -.055, -z0 - .026))
        self.box('Foot plate', (.62, .44, .036), plate, 'frame', self.tread, bevel=.010)
        self.box('Foot grip', (.56, .38, .006), plate + Matrix.Rotation(rad(self.tread), 3, 'X') @ Z * .0165, 'rubber', self.tread, bevel=.002)
        self.box('Foot post', (.40, .06, plate.z - .03), (0, plate.y - .08, (plate.z - .03) / 2), 'frame', bevel=.01)
        self.box('Floor rail', (.08, r1.y - plate.y + .16, .055), (0, (r1.y + plate.y - .08) / 2, .0275), 'frame', bevel=.01)
        self.box('Floor front', (.56, .07, .05), (0, plate.y - .10, .025), 'frame', bevel=.01)
        self.box('Floor back', (.56, .07, .05), (0, r1.y + .02, .025), 'frame', bevel=.01)
        self.box('Rail end', (.50, .06, .06), (0, r1.y + .01, r1.z), 'frame', bevel=.01)
        self.box('Rail foot', (.50, .08, .05), (0, r0.y, .025), 'frame', bevel=.01)

    def pose_hacksquat(self, p):
        down = self.hack_way * p
        self._hack_body(down)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.hack_foot + X * sx * .165, Vector((sx * .30, -1, .55)), self.tread, 10)
        d = self.slope * -down
        self.moving['sled'].matrix_world = Matrix.Translation(d)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, self.hack_grip + d + X * sx * .29, Vector((0, -math.sin(rad(self.HACK)), math.cos(rad(self.HACK)))), -self.slope, Vector((sx * .7, 1, 0)), .8)

    # --- lying leg curl --------------------------------------------------------------------------------

    FALL = (8, 13)                  # degrees the pad falls from the hips to the head, and to the knees

    def _face_down(self):
        self.reset()
        self.trunk((0, 0, .720), 90 + self.FALL[0])
        self.turn('neck_01', X, -8)
        self.turn('head', X, -10)
        self.shrug(back=-6, up=4, lean=90)

    def _curl_legs(self, flex):
        """Thighs on the pad, lower legs bent by `flex` degrees. Returns how far they point above level."""
        b, a = self.rig.data.bones, rad(self.FALL[1])
        up = flex - self.FALL[1]
        shin = Vector((0, math.cos(rad(up)), math.sin(rad(up))))
        for s, sx in (('l', 1), ('r', -1)):
            hip = self.head(f'thigh_{s}')
            knee = hip + Vector((sx * .03, math.cos(a), -math.sin(a))).normalized() * b['thigh_l'].length
            ankle = knee + shin * b['calf_l'].length * .999
            self.leg(s, ankle, knee - (hip + ankle) / 2 - Z * .02, 90 + up - 8, 3)
            self.curl_knee = Vector((0, knee.y, knee.z))
        return up

    def build_lyinglegcurl(self):
        self._face_down()
        self._curl_legs(6)
        co, b = self.torso(), self.rig.data.bones
        hip = Vector((0, 0, .720))
        thick = .075

        def pad(name, fall, y, lo, hi):
            """One half of the pad along the skin that lies on it, `lo` to `hi` from the hips."""
            u = Vector((0, y * math.cos(rad(fall)), -math.sin(rad(fall))))
            n = Vector((0, y * math.sin(rad(fall)), math.cos(rad(fall))))
            v = co - np.array(hip)
            on = (abs(v[:, 0]) < .15) & (v @ np.array(u) > lo + .06) & (v @ np.array(u) < hi - .04)
            top = float((v[on] @ np.array(n)).min()) + .008
            self.box(name, (.36, hi - lo, thick), hip + u * (lo + hi) / 2 + n * (top - thick / 2), 'pad', -y * fall, bevel=.026)
            return lambda along, off: hip + u * along + n * (top - off)
        front = pad('Chest pad', self.FALL[0], -1, -.02, .50)
        rear = pad('Thigh pad', self.FALL[1], 1, -.02, b['thigh_l'].length - .045)      # the knees are just past its edge
        for i, q in enumerate((front(.36, .10), rear(.20, .10))):
            self.box(f'Post {i}', (.07, .08, q.z), (0, q.y, q.z / 2), 'frame', bevel=.01)
        a, c = front(.44, .10), rear(.26, .10)
        self.box('Rail', (.07, c.y - a.y, .05), (0, (a.y + c.y) / 2, front(0, .10).z - .030), 'frame', bevel=.008)
        # The lever turns at the knees; its roller lies on the back of the leg just above the heel.
        knee = self.curl_knee.copy()
        root, down = self.empty('lever'), b['calf_l'].length - .070
        up = rad(6 - self.FALL[1])
        shin, out = np.array((0, math.cos(up), math.sin(up))), np.array((0, -math.sin(up), math.cos(up)))
        v = co - np.array(knee)
        near = (abs(v @ shin - down) < .035) & (abs(v[:, 0]) < .20)
        off = float((v[near] @ out).max()) + .050
        for sx in (-1, 1):
            self.rod(f'Pivot {sx}', (sx * .235, 0, 0), (sx * .285, 0, 0), .050, 'steel', root, bevel=.006)
            self.rod(f'Pivot cap {sx}', (sx * .280, 0, 0), (sx * .294, 0, 0), .028, 'accent', root, bevel=.004)
            self.box(f'Lever arm {sx}', (.030, down + .02, .045), (sx * .26, down / 2, 0), 'frame', parent=root, bevel=.008)
            self.box(f'Lever foot {sx}', (.030, .040, off + .03), (sx * .26, down, off / 2), 'frame', parent=root, bevel=.008)
            self.box(f'Knee post {sx}', (.045, .055, knee.z), (sx * .215, knee.y, knee.z / 2), 'frame', bevel=.008)
        self.rod('Roller', (-.225, down, off), (.225, down, off), .053, 'pad', root, bevel=.018)
        self.rod('Roller axle', (-.26, down, off), (.26, down, off), .012, 'steel', root)
        sh = self.head('upperarm_l')
        self.side_grips(sh.y + .02, sh.z - .37, .235)
        q = front(.40, .10)
        for sx in (-1, 1):                                          # they hang from the front end of the pad
            self.rod(f'Grip hanger {sx}', (sx * .10, q.y, q.z), (sx * .10, sh.y + .075, sh.z - .46), .014, 'steel', seg=14)
        self.rod('Hanger cross', (-.105, q.y, q.z), (.105, q.y, q.z), .014, 'steel', seg=14)
        self.tower('m', 0, sh.y - .62, 0, 1.36)
        self.base(sh.y - .62, knee.y, (knee.y, .50), (sh.y + .10, .46))

    def pose_lyinglegcurl(self, p):
        self._face_down()
        up = self._curl_legs(6 + 114 * p)
        self.hold_on()
        self.moving['lever'].matrix_world = Matrix.Translation(self.curl_knee) @ Matrix.Rotation(rad(up), 4, 'X')
        self.lift('m', .36 * p)

    # --- hip abduction ---------------------------------------------------------------------------------

    def build_abduction(self):
        self.SPREAD = (7, 40)
        self._spread_machine(1)

    def pose_abduction(self, p):
        self._spread_to(p)

    # --- hip adduction ---------------------------------------------------------------------------------

    def build_adduction(self):
        self.SPREAD = (40, 8)
        self._spread_machine(-1)

    def pose_adduction(self, p):
        self._spread_to(p)

    # --- seated calf raise -----------------------------------------------------------------------------

    CALF_STEP, CALF_TIP = .150, (-16, 34)

    def _calf_seat(self, p):
        self.reset()
        self.trunk((0, 0, .585), 3)
        self.turn('head', X, -3)
        tip = self.CALF_TIP[0] + (self.CALF_TIP[1] - self.CALF_TIP[0]) * p
        ankle = Vector((0, -.525, self.CALF_STEP)) + self.over_ball(tip)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .115, Vector((sx * .02, -.6, 1)), tip, 4)
            self.bend_toes(s, -tip)

    def _calf_pad(self):
        """Where the axle of the roller is: on the thigh, a hand's width behind the knee."""
        hip, knee = self.head('thigh_l'), self.head('calf_l')
        u = (knee - hip).normalized()
        n = Vector((0, u.z, -u.y)).normalized()
        q = hip + u * (self.rig.data.bones['thigh_l'].length - .085)
        return Vector((0, q.y, q.z)), n

    def build_seatedcalf(self):
        self._calf_seat(.5)
        q, n = self._calf_pad()
        co, r = self.torso(), .055
        u = Vector((0, n.z, -n.y)) * -1
        v = co - np.array(q)
        near = (abs(v @ np.array(u)) < .035) & (abs(co[:, 0]) < .20) & (abs(v @ np.array(n)) < .16)
        self.calf_off = float((v[near] @ np.array(n)).max()) + r - .004
        ends = []
        for p in (0, 1):
            self._calf_seat(p)
            q, n = self._calf_pad()
            ends.append(q + n * self.calf_off)
        a, b = ends
        pz = .56                                                    # the lever turns in front of the toes
        py = ((b.y ** 2 - a.y ** 2) + (b.z - pz) ** 2 - (a.z - pz) ** 2) / (2 * (b.y - a.y)) if abs(b.y - a.y) > .004 else -1.0
        py = min(max(py, -1.12), -.92)
        self.pivot = Vector((0, py, pz))
        root = self.empty('lever')
        long = ((a - self.pivot).length + (b - self.pivot).length) / 2
        for sx in (-1, 1):
            self.rod(f'Lever hub {sx}', (sx * .255, 0, 0), (sx * .325, 0, 0), .040, 'steel', root, bevel=.006)
            self.rod(f'Lever cap {sx}', (sx * .320, 0, 0), (sx * .333, 0, 0), .026, 'accent', root, bevel=.004)
            self.box(f'Lever {sx}', (.032, long + .02, .050), (sx * .275, long / 2, 0), 'frame', parent=root, bevel=.008)
            self.box(f'Front post {sx}', (.045, .06, pz + .03), (sx * .315, py, (pz + .03) / 2), 'frame', bevel=.008)
        self.rod('Roller', (-.235, long, 0), (.235, long, 0), r, 'pad', root, bevel=.018)
        self.rod('Roller axle', (-.275, long, 0), (.275, long, 0), .013, 'steel', root)
        self.calf_grip = Vector((0, long - .075, .150))
        for sx in (-1, 1):
            self.rod(f'Grip post {sx}', (sx * .260, long - .075, .02), (sx * .260, long - .075, .150), .012, 'steel', root, seg=14)
        self.rod('Grip bar', (-.268, long - .075, .150), (.268, long - .075, .150), .0165, 'rubber', root, bevel=.002)
        self.box('Peg beam', (.56, .05, .05), (0, .17, 0), 'frame', parent=root, bevel=.008)
        self.discs(root, .335, .17, 0, .150)
        # Seat, step and frame.
        self._calf_seat(0)
        self.seat_pad(-.17, .19, .36)
        edge = -.525
        self.box('Step', (.46, .13, .035), (0, edge - .030, self.CALF_STEP - .020), 'rubber', bevel=.010)
        self.box('Step post', (.36, .06, self.CALF_STEP - .04), (0, edge - .045, (self.CALF_STEP - .04) / 2), 'frame', bevel=.008)
        self.base(py, .14, (py, .70), (.12, .46))

    def pose_seatedcalf(self, p):
        self._calf_seat(p)
        q, n = self._calf_pad()
        way = q + n * self.calf_off - self.pivot
        a = math.atan2(way.z, way.y)
        m = Matrix.Translation(self.pivot) @ Matrix.Rotation(a, 4, 'X')
        self.moving['lever'].matrix_world = m
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, m @ (self.calf_grip + X * sx * .175), X * -sx, Vector((0, -1, -.15)), Vector((sx * .55, .75, -1)), .85)
