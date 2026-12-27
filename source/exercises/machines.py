# SPDX-License-Identifier: GPL-3.0-or-later
"""Machines. A lever turns around a joint of the figure, as on the real ones, so hands, shins and pads stay together
without any correction. Sleds travel on a straight rail."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, rad

EXERCISES = {
    'legpress': dict(id='leg-press', name='Leg press', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=108, el=11, at=(0, -.30, .70), dist=9.4, lens=88),
    'legextension': dict(id='leg-extension', name='Leg extension', equipment='Machine', working=['quads'], helping=[],
        beats=UP_FIRST, az=58, el=11, at=(0, -.10, .72), dist=8.8, lens=92),
    'legcurl': dict(id='seated-leg-curl', name='Seated leg curl', equipment='Machine', working=['hamstrings'], helping=['calves'],
        beats=UP_FIRST, az=70, el=6, at=(0, -.10, .72), dist=8.8, lens=92),
    'calfraise': dict(id='standing-calf-raise', name='Standing calf raise', equipment='Machine', working=['calves'], helping=[],
        beats=UP_FIRST, az=122, el=8, at=(0, -.10, 1.02), dist=9.4, lens=88),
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
