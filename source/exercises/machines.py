# SPDX-License-Identifier: GPL-3.0-or-later
"""Machines. A lever turns around a joint of the figure, as on the real ones, so hands, shins and pads stay together
without any correction. Sleds travel on a straight rail."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, positions, rad, soft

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
    'machinepulldown': dict(id='machine-lat-pulldown', name='Lat pulldown', equipment='Machine', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=140, el=12, at=(0, -.22, 1.02), dist=9.0, lens=92),
    'inclinechest': dict(id='machine-incline-chest-press', name='Incline chest press', equipment='Machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=UP_FIRST, az=44, el=12, at=(0, .02, .92), dist=10.4, lens=92),
    'seatedbackext': dict(id='machine-back-extension', name='Back extension', equipment='Machine', working=['lower back'], helping=['glutes', 'hamstrings'],
        beats=UP_FIRST, az=140, el=14, at=(0, -.24, .72), dist=9.6, lens=90),
    'assistedchinup': dict(id='assisted-chin-up', name='Assisted chin-up', equipment='Machine', working=['lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=140, el=6, at=(0, .05, 1.2), dist=11.4, lens=92),
    'assisteddip': dict(id='assisted-dip', name='Assisted dip', equipment='Machine', working=['chest'], helping=['triceps', 'front delts'],
        beats=DOWN_FIRST, az=52, el=9, at=(0, .02, 1.1), dist=10.4, lens=95),
    'assistedtridip': dict(id='assisted-triceps-dip', name='Assisted triceps dip', equipment='Machine', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=118, el=9, at=(0, -.1, 1.12), dist=12.0, lens=95),
    'onelegext': dict(id='single-leg-extension', name='Single-leg extension', equipment='Machine', working=['quads'], helping=[],
        beats=UP_FIRST, az=54, el=11, at=(0, -.1, .72), dist=8.8, lens=92),
    'onelegpress': dict(id='single-leg-press', name='Single-leg press', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings'],
        beats=DOWN_FIRST, az=100, el=11, at=(0, -.3, .7), dist=9.4, lens=88),
    'calfpress': dict(id='leg-press-calf-raise', name='Calf raise on the leg press', equipment='Machine', working=['calves'], helping=[],
        beats=UP_FIRST, az=112, el=12, at=(0, -.3, .7), dist=9.4, lens=88),
    'highrow': dict(id='machine-high-row', name='High row', equipment='Machine', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=136, el=12, at=(0, -.24, .92), dist=9.2, lens=92),
    'machinelateral': dict(id='machine-lateral-raise', name='Lateral raise', equipment='Machine', working=['side delts'], helping=['front delts'],
        beats=UP_FIRST, az=34, el=11, at=(0, 0, .82), dist=9.4, lens=95),
    'crunchmachine': dict(id='machine-crunch', name='Crunch', equipment='Machine', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=10, at=(0, 0, .8), dist=9.2, lens=92),
    'isochest': dict(id='iso-lateral-chest-press', name='Iso-lateral chest press', equipment='Machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=UP_FIRST, az=44, el=12, at=(0, 0, .86), dist=10.0, lens=92),
    'isorow': dict(id='iso-lateral-row', name='Iso-lateral row', equipment='Machine', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=136, el=13, at=(0, -.3, .88), dist=10.4, lens=90),
    'isopulldown': dict(id='iso-lateral-pulldown', name='Iso-lateral pulldown', equipment='Machine', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=140, el=12, at=(0, -.36, 1.02), dist=10.8, lens=95),
    'machinecurl': dict(id='machine-curl', name='Biceps curl', equipment='Machine', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=52, el=14, at=(0, -.28, .74), dist=9.6, lens=90),
    'preachermachine': dict(id='machine-preacher-curl', name='Preacher curl', equipment='Machine', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=58, el=14, at=(0, -.16, .72), dist=9.4, lens=90),
    'triextension': dict(id='machine-triceps-extension', name='Triceps extension', equipment='Machine', working=['triceps'], helping=[],
        beats=UP_FIRST, az=104, el=10, at=(0, -.28, .78), dist=9.6, lens=90),
    'thrustmachine': dict(id='machine-hip-thrust', name='Hip thrust', equipment='Machine', working=['glutes'], helping=['hamstrings', 'quads'],
        beats=UP_FIRST, az=62, el=13, at=(0, .16, .58), dist=10.2, lens=92),
    'kickmachine': dict(id='machine-glute-kickback', name='Glute kickback', equipment='Machine', working=['glutes'], helping=['hamstrings'],
        beats=UP_FIRST, az=122, el=9, at=(0, -.12, .9), dist=10.6, lens=90),
    'machinedecline': dict(id='machine-decline-chest-press', name='Decline chest press', equipment='Machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=UP_FIRST, az=48, el=11, at=(0, 0, .74), dist=9.6, lens=92),
    'pullovermachine': dict(id='machine-pullover', name='Pullover', equipment='Machine', working=['lats'], helping=['rear delts', 'triceps'],
        beats=UP_FIRST, az=128, el=11, at=(0, .12, .9), dist=10.4, lens=95),
    'shrugmachine': dict(id='machine-shrug', name='Shrug', equipment='Machine', working=['traps'], helping=[],
        beats=UP_FIRST, az=138, el=11, at=(0, .3, .9), dist=10.4, lens=95),
    'dipmachine': dict(id='machine-dip', name='Seated dip', equipment='Machine', working=['triceps'], helping=['chest', 'front delts'],
        beats=UP_FIRST, az=118, el=11, at=(0, .16, .78), dist=10.0, lens=95),
    'pendulumsquat': dict(id='pendulum-squat', name='Pendulum squat', equipment='Machine', working=['quads'], helping=['glutes', 'inner thighs'],
        beats=DOWN_FIRST, az=58, el=11, at=(0, .3, .92), dist=11.4, lens=88),
    'beltsquat': dict(id='belt-squat', name='Belt squat', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=62, el=11, at=(0, -.3, .92), dist=11.0, lens=88),
    'vsquat': dict(id='v-squat', name='V-squat', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings'],
        beats=DOWN_FIRST, az=58, el=11, at=(0, .3, .98), dist=11.8, lens=88),
    'levelpress': dict(id='horizontal-leg-press', name='Horizontal leg press', equipment='Machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=UP_FIRST, az=62, el=12, at=(0, -.56, .64), dist=11.4, lens=88),
    'standingcurl': dict(id='standing-leg-curl', name='Standing leg curl', equipment='Machine', working=['hamstrings'], helping=['calves'],
        beats=UP_FIRST, az=118, el=9, at=(0, -.14, .9), dist=10.4, lens=90),
    'reversehyper': dict(id='reverse-hyperextension', name='Reverse hyperextension', equipment='Machine', working=['glutes', 'hamstrings'], helping=['lower back'],
        beats=UP_FIRST, az=118, el=13, at=(0, .06, .72), dist=10.6, lens=90),
    'gluteham': dict(id='glute-ham-raise', name='Glute-ham raise', equipment='Machine', working=['hamstrings'], helping=['glutes', 'lower back'],
        beats=DOWN_FIRST, az=110, el=10, at=(0, -.14, .96), dist=12.4, lens=95),
    'torsomachine': dict(id='machine-torso-rotation', name='Torso rotation', equipment='Machine', working=['obliques'], helping=['abs'],
        beats=[(1.7, 1), (.35, 1), (1.7, 0), (.35, 0)], az=34, el=13, at=(0, .1, .8), dist=10.0, lens=92),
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
            self.rod(f'Thigh axle {sx}', (sx * .20, y, z), (sx * .222, y, z), .012, 'steel')
            self.box(f'Thigh arm {sx}', (.020, .045, z - self.seat_top + .16), (sx * .222, y, (z + self.seat_top) / 2 - .06), 'frame', bevel=.008)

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

    def _calf_body(self, tip, back=.085, lean=2):
        self.reset()
        b = self.rig.data.bones
        ball = Vector((0, 0, self.STEP))
        ankle = ball + self.over_ball(tip)
        reach = (b['thigh_l'].length + b['calf_l'].length) * .9975
        y = ball.y + back
        side = .115 - b['thigh_l'].head_local.x
        self.trunk((0, y, ankle.z + math.sqrt(reach ** 2 - (y - ankle.y) ** 2 - side ** 2)), lean)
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
            self.box('Pad post ' + s, (.034, .045, .02 + hip.z - low), (x + sx * side * .020, -at + .06, (hip.z + low) / 2), 'frame', parent=root, bevel=.008)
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

    def _plate(self, name, y, z, front=1):
        """A plate across the uprights of the tower at y, in front of its weights: here a beam can end."""
        self.box(name, (.42, .022, .09), (0, y + front * .058, z), 'frame', bevel=.006)
        for sx in (-1, 1):
            self.box(f'{name} ear {sx}', (.060, .075, .09), (sx * .185, y + front * .030, z), 'frame', bevel=.006)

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
        self._fly_arms(90 - 88 * p, 22)                             # the fists meet, the levers do not
        self.lift('m', .40 * p)

    # --- reverse fly -----------------------------------------------------------------------------------

    def build_reardelt(self):
        self._facing_pad()
        self.shrug(back=-4)
        self.fly_r, self.fly_z = self._fly_arms(6, 12, 'l')
        sh = self.head('upperarm_l')
        high = self.head('head').z + .34
        self.seat_pad(-.20, .16, .32)
        back = sh.y - self.fly_r - .19                              # the grips swing past in front of the weights
        self.tower('m', 0, back, 0, high + .10)
        z = self.seat + .46 if hasattr(self, 'seat') else .96
        self.chest_pad(z, .44, back + .055)
        self._plate('Chest plate', back, z)
        self._fly_levers(high)
        self.box('Beam', (.07, sh.y - back + .04, .07), (0, (sh.y + back) / 2, high + .10), 'frame', bevel=.01)
        self.box('Beam cross', (2 * sh.x + .10, .07, .06), (0, sh.y, high + .085), 'frame', bevel=.01)
        self.base(back, .20, (.16, .46))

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
        self.chest_pad(.98, .40, -.805)
        self._plate('Chest plate', -.86, .98)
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
        self.chest_pad(.98, .40, -.725)
        self._plate('Chest plate', -.78, .98)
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
        self.SPREAD = (40, 9)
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

    # --- used by several of the following --------------------------------------------------------------

    LEVER_X = .345                  # the levers run beside the elbows

    def _elbow_levers(self, hand):
        """Two levers, joined, that turn about the line through both elbows. Their -Y runs along the forearms to `hand`."""
        e = self.head('lowerarm_l')
        self.elbow = Vector((0, e.y, e.z))
        root, r, x = self.empty('lever'), (hand - self.elbow).length, self.LEVER_X
        for sx in (-1, 1):
            self.rod(f'Lever hub {sx}', (sx * (x - .030), 0, 0), (sx * (x + .030), 0, 0), .044, 'steel', root, bevel=.006)
            self.rod(f'Lever cap {sx}', (sx * (x + .026), 0, 0), (sx * (x + .040), 0, 0), .028, 'accent', root, bevel=.004)
            self.box(f'Lever {sx}', (.034, r + .025, .046), (sx * x, -(r + .025) / 2, 0), 'frame', parent=root, bevel=.008)
            self.box(f'Lever post {sx}', (.050, .075, e.z - .03), (sx * (x + .065), e.y, (e.z - .03) / 2), 'frame', bevel=.008)
            self.box(f'Lever bearing {sx}', (.060, .090, .090), (sx * (x + .065), e.y, e.z), 'frame', bevel=.010)
        self.cross('Lever foot', e.y, 2 * x + .20, True)
        return root, r

    def _turn_lever(self, hand):
        v = hand - self.elbow
        self.moving['lever'].matrix_world = Matrix.Translation(self.elbow) @ Matrix.Rotation(-math.atan2(v.z, -v.y), 4, 'X')

    def _stack_ahead(self):
        """The weights stand in front of the machine."""
        y = self.elbow.y - .62
        self.tower('m', 0, y, 0, 1.30)
        self.box('Machine rail', (.08, self.elbow.y - y, .055), (0, (self.elbow.y + y) / 2, .0275), 'frame', bevel=.01)

    def build_assisteddip(self):
        self.build_dip()
        self.DECK_Y = -.020
        y = -.66
        self.tower('m', 0, y, 0, 1.62)
        slide = y + .155                                            # clear of the pin that rises behind it
        self.rod('Slide post', (0, slide, .03), (0, slide, 1.30), .030, 'steel')
        self.box('Slide head', (.09, .24, .06), (0, y + .10, 1.30), 'frame', bevel=.01)
        self.box('Slide foot', (.10, .26, .05), (0, y + .11, .025), 'frame', bevel=.01)
        deck = self.empty('deck')
        arm = slide - self.DECK_Y
        self.box('Knee pad', (.40, .38, .075), (0, .12, -.0375), 'pad', parent=deck, bevel=.026)
        self.box('Deck', (.34, .28, .05), (0, .12, -.10), 'frame', parent=deck, bevel=.01)
        self.box('Deck arm', (.07, .10 - arm, .06), (0, (arm + .10) / 2, -.13), 'frame', parent=deck, bevel=.01)
        self.box('Deck sleeve', (.10, .10, .20), (0, arm, -.13), 'frame', parent=deck, bevel=.012)
        self.deck_high = self._assisted_dip(0)

    def _assisted_dip(self, p):
        self._dip(p, 16 + 12 * p, .42)
        return self._on_deck()

    def pose_assisteddip(self, p):
        self.lift('m', (self.deck_high if hasattr(self, 'deck_high') else 0) - self._assisted_dip(p))

    def _beam(self, name, a, b, wide, high, mat='frame', parent=None):
        """A square tube from a to b, both at the same x."""
        a, b = Vector(a), Vector(b)
        d = b - a
        self.box(name, (wide, d.length, high), (a + b) / 2, mat, math.degrees(math.atan2(d.z, d.y)), parent, bevel=.010)

    def _far(self, flex):
        """From hip to ankle with the knee bent by `flex` degrees."""
        b = self.rig.data.bones
        a, c = b['thigh_l'].length, b['calf_l'].length
        return math.sqrt(a * a + c * c + 2 * a * c * math.cos(rad(flex)))

    def _swing_body(self, turn):
        """Back and shoulders ride on an arm that has turned by `turn` degrees. Returns how the arm lies now."""
        lean = self.arm_lean + turn
        r = Matrix.Rotation(rad(turn), 3, 'X')
        self.reset()
        self.trunk(self.arm_axle + r @ (self.arm_hip - self.arm_axle), lean)
        low, chest, neck, head = self.fit['lie']
        for n, d in (('spine_01', low), ('spine_03', chest), ('neck_01', neck + 6), ('head', head + 6)):
            self.turn(n, X, d)
        self.shrug(back=8, lean=lean)
        return Matrix.Translation(self.arm_axle) @ r.to_4x4() @ Matrix.Translation(-self.arm_axle)

    def _swing_machine(self, lean, leg, axle, tread, deep, plates, weight=False):
        """lean: of the trunk at the top; leg: how far the legs lean back; axle: where the arm turns, seen from the hips;
        deep: how far the knees bend; plates: how far along the arm they sit; weight: a counterweight behind the axle."""
        self.arm_lean, self.tread = lean, tread
        b = self.rig.data.bones
        z0 = b['foot_l'].head_local.z
        self.arm_foot = foot = Vector((0, 0, .30))
        self.arm_hip = foot + Vector((0, math.sin(rad(leg)), math.cos(rad(leg)))) * self._far(13)
        self.arm_axle = self.arm_hip + Vector((0, *axle))
        self.arm_turn = 0
        end = self._far(deep)
        while (self.arm_axle + Matrix.Rotation(rad(self.arm_turn), 3, 'X') @ (self.arm_hip - self.arm_axle) - foot).length > end:
            self.arm_turn += .25
            assert self.arm_turn < 45, 'the arm never gets that deep'
        self._swing_body(0)
        g = rad(90 + lean)
        slope, front = Vector((0, math.cos(g), math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))
        co = self.torso()
        up = (co - np.array(self.arm_hip)) @ np.array(slope)
        back = float((co[(abs(co[:, 0]) < .13) & (up > .10) & (up < .60)] @ np.array(front)).min()) + .006
        on = lambda u, off: front * (back - off) + slope * (self.arm_hip.dot(slope) + u)
        arm, tilt = self.empty('sled'), 90 + lean
        self.box('Back pad', (.34, .80, .075), on(.34, .0375), 'pad', tilt, arm, bevel=.026)
        self.box('Pad plate', (.22, .60, .04), on(.34, .090), 'frame', tilt, arm, bevel=.010)
        for sx in (-1, 1):
            over = (abs(co[:, 0] - sx * .125) < .035) & (up > .40) & (up < .62)
            t = float(up[over].max())
            self.box(f'Shoulder pad {sx}', (.10, .075, .19), on(t + .048, -.085) + X * sx * .125, 'rubber', tilt, arm, bevel=.026)
            self.box(f'Shoulder arm {sx}', (.05, .05, .24), on(t + .112, -.02) + X * sx * .125, 'frame', tilt, arm, bevel=.01)
            self.rod(f'Yoke grip {sx}', on(t + .02, -.13) + X * sx * .235, on(t + .02, -.29) + X * sx * .235, .0165, 'rubber', arm, bevel=.002)
            self.rod(f'Yoke arm {sx}', on(t + .02, -.14) + X * sx * .235, on(t + .105, -.11) + X * sx * .125, .012, 'steel', arm, seg=12)
        self.arm_grip = (on(t + .02, -.215), slope, front)
        self.box('Yoke', (.32, .06, .06), on(t + .112, .09), 'frame', tilt, arm, bevel=.01)
        self.box('Spine', (.08, t - .05, .06), on((t + .16) / 2, .115), 'frame', tilt, arm, bevel=.01)
        a = self.arm_axle
        hold = on(.42, .135)
        self.box('Arm cross', (.68, .07, .07), hold, 'frame', tilt, arm, bevel=.01)
        way = (a - hold).normalized()
        for sx in (-1, 1):
            self._beam(f'Arm {sx}', hold + X * sx * .31 - way * .03, a + X * sx * .31 + way * (.30 if weight else .05), .055, .085, 'frame', arm)
            self.rod(f'Axle hub {sx}', a + X * sx * .275, a + X * sx * .345, .052, 'steel', arm, bevel=.006)
            self.rod(f'Axle cap {sx}', a + X * sx * .455, a + X * sx * .470, .030, 'accent', bevel=.004)
            self.box(f'Post {sx}', (.07, .09, a.z + .05), (sx * .41, a.y, (a.z + .05) / 2), 'frame', bevel=.01)
            self._beam(f'Brace {sx}', (sx * .41, a.y - .50, .05), (sx * .41, a.y - .02, a.z * .62), .05, .05)
            self.box(f'Floor side {sx}', (.07, a.y + .20 + .30, .055), (sx * .41, (a.y + .20 - .30) / 2, .0275), 'frame', bevel=.01)
        self.rod('Axle', a - X * .455, a + X * .455, .022, 'steel', bevel=.004)
        self.box('Floor back', (.88, .07, .055), (0, a.y + .18, .0275), 'frame', bevel=.01)
        if weight:
            self.box('Counterweight', (.60, .13, .15), a + way * .30, 'rubber', math.degrees(math.atan2(way.z, way.y)), arm, bevel=.014)
        q = hold.lerp(a, plates)
        self.discs(arm, .40, q.y, q.z, .19)
        r = Matrix.Rotation(rad(tread), 3, 'X')
        plate = foot + r @ Vector((0, -.055, -z0 - .018))
        self.box('Foot plate', (.66, .44, .036), plate, 'frame', tread, bevel=.010)
        self.box('Foot grip', (.60, .38, .006), plate + r @ Z * .0165, 'rubber', tread, bevel=.002)
        self.box('Foot post', (.50, .22, plate.z - .05), (0, plate.y, (plate.z - .05) / 2), 'frame', bevel=.012)
        self.box('Floor front', (.88, .07, .055), (0, -.27, .0275), 'frame', bevel=.01)

    def _pose_swing(self, p):
        m = self._swing_body(self.arm_turn * p)
        self.moving['sled'].matrix_world = m
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.arm_foot + X * sx * .165, Vector((sx * .30, -1, .45)), self.tread, 10)
        at, slope, front = self.arm_grip
        r = m.to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, m @ (at + X * sx * .235), r @ -front, r @ slope, r @ Vector((sx * .55, .1, -1)), .8)

    def _own_plates(self, out, share, r):
        """Every lever carries its own plates, `share` of the way from its joint to the hand."""
        for s, sx in (('l', 1), ('r', -1)):
            root, x, y = self.moving['lever_' + s], sx * out, -self.arc_r * share
            self.rod('Peg ' + s, (x, y, 0), (x + sx * .165, y, 0), .022, 'steel', root, bevel=.003)
            first = len(self.gear)
            for i in range(2):
                self.rubber_disc(f'Plate {s}{i}', x + sx * (.030 + .048 * i), x + sx * (.074 + .048 * i), r, root)
            for o, _ in self.gear[first:]:
                o.location = (0, y, 0)

    MPULL_X, MPULL_SIDE = .285, .400

    # --- lat pulldown ----------------------------------------------------------------------------------

    def build_machinepulldown(self):
        self.seat = .60
        self._pulldown_body(1)
        co = self.torso()
        self.seat_top = sz = float(co[(abs(co[:, 0]) < .2) & (abs(co[:, 1]) < .12), 2].min()) + .014
        self.box('Seat pad', (.34, .38, .075), (0, -.03, sz - .037), 'pad', bevel=.028)
        self.rod('Seat post', (0, -.04, .05), (0, -.04, sz - .07), .036, 'frame', bevel=.004)
        knee = self.head('calf_l')
        tz = float(co[(abs(co[:, 1] - (knee.y + .115)) < .03) & (abs(abs(co[:, 0]) - .17) < .06), 2].max())
        self.rod('Thigh pad', (-.27, knee.y + .115, tz + .058), (.27, knee.y + .115, tz + .058), .062, 'pad', bevel=.02)
        self.rod('Pad axle', (-.30, knee.y + .115, tz + .058), (.30, knee.y + .115, tz + .058), .012, 'steel')
        self.box('Pad post', (.05, .05, tz - .002), (0, knee.y - .02, (tz + .058) / 2 + .03), 'frame', bevel=.008)
        self.box('Pad arm', (.05, .17, .05), (0, knee.y + .045, tz + .058), 'frame', bevel=.008)
        # From nearly straight arms down to the height of the shoulders, in front of them.
        sh, reach = self.head('upperarm_l'), self.reach('l', .988)
        a = Vector((0, sh.y - .150, 0))
        a.z = sh.z + math.sqrt(reach ** 2 - .150 ** 2 - (self.MPULL_X - sh.x) ** 2)
        self._pulldown_body(0)
        sh = self.head('upperarm_l')
        b = Vector((0, sh.y - .165, sh.z + .010))
        ty = knee.y - .44
        self.swing_arms(a, b, self.MPULL_X, self.MPULL_SIDE, py=ty - .02)
        q = self.pivot
        self.tower('m', 0, ty - .16, 0, q.z - .10)
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .08, q.z + .05), (sx * (self.MPULL_SIDE - .058), q.y, (q.z + .05) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (2 * self.MPULL_SIDE - .10, .06, .06), (0, q.y - .02, q.z - .16), 'frame', bevel=.01)
        self.box('Floor rail', (.09, .30 - ty, .06), (0, (.22 + ty) / 2, .03), 'frame', bevel=.01)
        self.box('Floor cross', (.56, .09, .052), (0, .20, .026), 'frame', bevel=.01)
        self.box('Tower foot', (2 * self.MPULL_SIDE - .06, .12, .052), (0, ty, .026), 'frame', bevel=.01)

    def pose_machinepulldown(self, p):
        self._pulldown_body(raise_=(1 - p) ** 1.3)
        at = self.swing_to(p)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.75 - .20 * p), -.35 + .42 * p, -.6 - .25 * p))
            self.hold(s, at + X * sx * self.MPULL_X, X * -sx, Vector((-sx * .02, -.05, 1)), pole, .8)
        self.lift('m', .36 * p)

    # --- incline chest press ---------------------------------------------------------------------------

    def _incline_seat(self):
        self._recline(60, .52, 6)
        self.feet((.22, -.46), 12, .5)

    INCLINE_X, INCLINE_SIDE = .290, .450

    def build_inclinechest(self):
        self._incline_seat()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        lean = -30
        sh, reach, co = self.head('upperarm_l'), self.reach('l', .985), self.torso()
        z = sh.z - .040                                             # level with the upper chest
        front = float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - z) < .04), 1].min())
        self.shrug(back=-12, lean=lean)
        sh = self.head('upperarm_l')
        flat = math.sqrt(reach ** 2 - (self.INCLINE_X - sh.x) ** 2)
        way = rad(47)                                               # up and forward
        self.swing_arms(Vector((0, front - .015, z)), sh + Vector((-sh.x, -flat * math.cos(way), flat * math.sin(way))),
                        self.INCLINE_X, self.INCLINE_SIDE, py=.50)
        q = self.pivot
        self.tower('m', 0, .74, 180, 1.62)
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .08, q.z + .05), (sx * (self.INCLINE_SIDE - .058), q.y, (q.z + .05) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (2 * self.INCLINE_SIDE - .10, .06, .06), (0, q.y - .02, q.z - .10), 'frame', bevel=.01)
        self.box('Pad post', (.07, .34, .06), (0, .50, .80), 'frame', bevel=.008)
        self.base(-.40, .74, (-.30, .50), (q.y, 2 * self.INCLINE_SIDE - .04))

    def pose_inclinechest(self, p):
        self._incline_seat()
        self.shrug(back=-12 * soft(p), lean=-30)
        at = self.swing_to(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.INCLINE_X, X * -sx, Vector((0, -1, .9)), Vector((sx * .80, .25, -.70)), .85)
        self.lift('m', .34 * p)

    # --- back extension --------------------------------------------------------------------------------

    BACK_LEAN = (25, -20)

    def _back_body(self, lean):
        self.reset()
        self.trunk((0, 0, .58), lean)
        self.turn('neck_01', X, -.10 * lean)
        self.turn('head', X, -.15 * lean)
        for s, sx in (('l', 1), ('r', -1)):                         # feet on a sloping plate, knees bent
            self.leg(s, Vector((sx * .130, -.590, .262)), Vector((sx * .10, -.5, 1)), -26, 6)

    def build_seatedbackext(self):
        self._back_body(0)
        co, hip = self.torso(), Vector((0, 0, .58))
        up, wide = .400, .060
        on = (abs(co[:, 0]) < .16) & (abs(co[:, 2] - hip.z - up) < wide)
        back = float(co[on, 1].max()) - .004
        root = self.empty('lever')                                  # it turns at the hips, together with the trunk
        self.box('Back pad', (.40, .075, .170), (0, back + .036, up), 'pad', parent=root, bevel=.028)
        self.box('Pad plate', (.34, .022, .13), (0, back + .082, up), 'frame', parent=root, bevel=.006)
        for sx in (-1, 1):
            self.rod(f'Hub {sx}', (sx * .255, 0, 0), (sx * .325, 0, 0), .050, 'steel', root, bevel=.006)
            self.rod(f'Hub cap {sx}', (sx * .320, 0, 0), (sx * .334, 0, 0), .028, 'accent', root, bevel=.004)
            q = Vector((sx * .275, back + .085, up))
            self.box(f'Arm low {sx}', (.034, back + .085, .046), (sx * .275, (back + .085) / 2, 0), 'frame', parent=root, bevel=.008)
            self.box(f'Arm {sx}', (.034, .046, up + .05), (sx * .275, q.y, up / 2), 'frame', parent=root, bevel=.008)
            self.box(f'Hub post {sx}', (.045, .07, hip.z + .03), (sx * .315, 0, (hip.z + .03) / 2), 'frame', bevel=.008)
        self.box('Arm cross', (.58, .046, .046), (0, back + .088, up), 'frame', parent=root, bevel=.008)
        self.seat_pad(-.22, .12, .36)
        g = rad(26)
        n = Vector((0, math.sin(g), math.cos(g)))
        sole = Vector((0, -.590, .262)) - n * (self.rig.data.bones['foot_l'].head_local.z + .019)
        plate = sole + Vector((0, -math.cos(g), math.sin(g))) * .060
        self.box('Foot plate', (.46, .36, .022), plate, 'rubber', -26, bevel=.008)
        self.box('Foot post', (.07, .07, plate.z), (0, plate.y, plate.z / 2), 'frame', bevel=.008)
        self.tower('m', 0, -1.06, 0, 1.40)                          # in front, so that nothing hides the back
        self.base(-1.06, .36, (0, .70), (.34, .50))

    def pose_seatedbackext(self, p):
        lean = self.BACK_LEAN[0] + (self.BACK_LEAN[1] - self.BACK_LEAN[0]) * p
        self._back_body(lean)
        self._hands_on_ribs()
        self.moving['lever'].matrix_world = Matrix.Translation((0, 0, .58)) @ Matrix.Rotation(rad(lean), 4, 'X')
        self.lift('m', .28 * p)

    # --- assisted chin-up ------------------------------------------------------------------------------

    def build_assistedchinup(self):
        self.PULL_GRIP, self.PULL_SLEEVE, self.BAR_HIGH = .205, (.10, .31), 2.14
        self.build_assistedpullup()

    def pose_assistedchinup(self, p):
        self.pose_chinup(p)
        self._on_deck()
        self.lift('m', .50 * (1 - p))

    # --- assisted triceps dip --------------------------------------------------------------------------

    def build_assistedtridip(self):
        def assisted(p):
            self._dip(p, 5 + 7 * p, .05)
            return self._on_deck()
        self._assisted_dip = assisted
        self.build_assisteddip()

    def pose_assistedtridip(self, p):
        self.pose_assisteddip(p)

    # --- single-leg extension --------------------------------------------------------------------------

    def build_onelegext(self):
        self.build_legextension()

    def pose_onelegext(self, p):
        self._knee_body(78)
        self._shins(-8 + 92 * p)
        self._shin_at('r', -8)                                      # the other leg stays down
        self.hold_on()
        self.lift('m', .36 * p)

    # --- single-leg press ------------------------------------------------------------------------------

    def build_onelegpress(self):
        self.build_legpress()

    def pose_onelegpress(self, p):
        self._sled_body()
        b = self.rig.data.bones
        a, c = b['thigh_l'].length, b['calf_l'].length
        self.sled_d = tuple(math.sqrt(a * a + c * c + 2 * a * c * math.cos(rad(flex))) for flex in (12, 95))
        at = self._ankles(p)
        self.leg('l', at + X * .115, Vector((.16, 0, 0)) + self.over, -(90 + self.RAIL), 3)
        self.leg('r', Vector((-.165, -.640, b['foot_r'].head_local.z)), Vector((-.06, -.5, 1)), 0, 8)      # the other foot stands on the floor
        self.moving['sled'].matrix_world = Matrix.Translation(at - self._ankles(0))
        self.hold_on()

    # --- calf raise on the leg press -------------------------------------------------------------------

    CALF_PRESS = (-17, 32)          # the heels go past the edge of the plate, then the balls of the feet push it away

    def build_calfpress(self):
        self.build_legpress()

    def pose_calfpress(self, p):
        self._sled_body()
        b = self.rig.data.bones
        hip = Vector((0, *self.head('thigh_l').yz))
        tip = self.CALF_PRESS[0] + (self.CALF_PRESS[1] - self.CALF_PRESS[0]) * p
        turn = tip - 90 - self.RAIL
        ankle = self.over_ball(tip, -90 - self.RAIL)                # seen from the ball of the foot
        long = (b['thigh_l'].length + b['calf_l'].length) * .9955
        off = self.over * -.185 + ankle                             # the balls are just above the lower edge of the plate
        s = -off.dot(self.along) + math.sqrt(long ** 2 - .03 ** 2 - off.dot(self.over) ** 2)
        for q, sx in (('l', 1), ('r', -1)):
            self.leg(q, hip + self.along * s + off + X * sx * .115, Vector((sx * .10, 0, 0)) + self.over, turn, 4)
            self.bend_toes(q, -tip)
        plate = (self._ankles(0) - hip).dot(self.along) + self.sole + .002
        self.moving['sled'].matrix_world = Matrix.Translation(self.along * (s - plate))
        self.hold_on()

    # --- high row --------------------------------------------------------------------------------------

    HIGH_X, HIGH_SIDE = .245, .400

    def build_highrow(self):
        self._facing_pad()
        self.seat_pad(-.20, .16, .32)
        self.shrug(back=-6, up=16)
        sh, reach = self.head('upperarm_l'), self.reach('l', .970)
        way = Vector((0, -.80, .60))                                # the long arms point forward and up
        far = math.sqrt(reach ** 2 - (self.HIGH_X - sh.x) ** 2)
        a = Vector((0, sh.y, sh.z)) + way * far
        self._facing_pad()
        self.shrug(back=17, up=-4)
        sh = self.head('upperarm_l')
        b = Vector((0, sh.y - .080, sh.z - .190))
        self.swing_arms(a, b, self.HIGH_X, self.HIGH_SIDE, pz=sh.z + .34)
        q = self.pivot
        self.tower('m', 0, -1.02, 0, q.z + .05)
        self.chest_pad(.93, .32, -.965)
        self._plate('Chest plate', -1.02, .93)
        co, knee = self.torso(), self.head('calf_l')
        y = knee.y + .150
        tz = float(co[(abs(co[:, 1] - y) < .04) & (abs(abs(co[:, 0]) - .20) < .08), 2].max())
        self.rod('Thigh pad', (-.29, y, tz + .054), (.29, y, tz + .054), .055, 'pad', bevel=.02)
        self.box('Thigh pad post', (.05, .05, tz), (0, y, tz / 2 + .03), 'frame', bevel=.008)
        out = self.HIGH_SIDE + .075                                 # outside the levers, so that the grips pass between
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, q.y + 1.02 + .07, .07), (sx * out, (q.y - 1.02) / 2, q.z), 'frame', bevel=.01)
        self.box('Arm cross', (2 * out + .055, .07, .07), (0, -1.02, q.z + .035), 'frame', bevel=.01)
        self.base(-1.02, .20, (.17, .56), (-1.02, .56))

    def pose_highrow(self, p):
        self._facing_pad()
        self.shrug(back=-6 + 23 * soft(p), up=16 - 20 * p)
        at = self.swing_to(p)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.62 - .22 * p), -.10 + .70 * p, -.95))
            self.hold(s, at + X * sx * self.HIGH_X, X * -sx, Vector((0, -.8, .6)), pole, .85)
        self.lift('m', .36 * p)

    # --- lateral raise ---------------------------------------------------------------------------------

    def _raise_seat(self):
        self._recline(84, .50)
        self.feet((.20, -.42), 12, .3)

    def build_machinelateral(self):
        self._raise_seat()
        self.back_pad(.04, .66)
        self.seat_pad(-.34, .10)
        self.shrug(up=5)
        sh = self.head('upperarm_l')
        upper, fore = self.pb('upperarm_l').bone.length, self.pb('lowerarm_l').bone.length
        behind = self._behind(.45, .13).y                           # the levers turn behind the back pad
        self.raise_pivot = Vector((sh.x, behind, sh.z))
        for s, sx in (('l', 1), ('r', -1)):                         # drawn for an arm that hangs down, the forearm straight ahead
            root, low, out = self.empty('lever_' + s), -(upper - .045), sx * .098
            grip = Vector((0, sh.y - fore - .072 - behind, -upper))
            self.rod('Lever hub ' + s, (0, -.040, 0), (0, .060, 0), .040, 'steel', root, bevel=.006)
            self.rod('Lever cap ' + s, (0, -.052, 0), (0, -.038, 0), .026, 'accent', root, bevel=.004)
            self.box('Lever ' + s, (.050, .036, -low + .02), (0, 0, low / 2), 'frame', parent=root, bevel=.008)
            self.rod('Lever foot ' + s, (-sx * .015, 0, low), (out, 0, low), .018, 'frame', root)
            self.rod('Lever axle ' + s, (out, .012, low), (out, grip.y, low), .0125, 'steel', root, seg=16)
            self.rod('Arm pad ' + s, (out, sh.y - behind + .055, low), (out, sh.y - behind - .165, low), .046, 'pad', root, bevel=.016)
            self.rod('Lever turn ' + s, (out, grip.y, low + .035), (0, grip.y, low + .035), .0125, 'steel', root, seg=16)
            self.rod('Lever drop ' + s, (out, grip.y, low + .035), (out, grip.y, low), .0125, 'steel', root, seg=16)
            self.rod('Lever grip ' + s, (0, grip.y, low + .045), (0, grip.y, -upper - .062), .0175, 'rubber', root, bevel=.003)
        self.tower('m', 0, .46, 180, 1.50)
        self.box('Lever beam', (2 * sh.x + .10, .06, .08), (0, behind + .075, sh.z), 'frame', bevel=.01)
        self.box('Beam arm', (.08, .46 - behind - .07, .07), (0, (behind + .10 + .46) / 2, sh.z), 'frame', bevel=.01)
        self.base(-.40, .46, (-.30, .50))

    def pose_machinelateral(self, p):
        self._raise_seat()
        self.shrug(up=12 * soft(p))
        a = rad(13 + 75 * p)
        for s, sx in (('l', 1), ('r', -1)):
            m = Matrix.Rotation(-sx * a, 4, 'Y')
            self.arm(s, m @ -Z, -Y, m @ Z, False)
            pivot = Vector((sx * self.raise_pivot.x, self.raise_pivot.y, self.raise_pivot.z))
            v = self.head(f'lowerarm_{s}') - pivot
            self.moving['lever_' + s].matrix_world = Matrix.Translation(pivot) @ Matrix.Rotation(-math.atan2(v.x, -v.z), 4, 'Y')
        self.lift('m', .34 * p)

    # --- crunch ----------------------------------------------------------------------------------------

    CRUNCH = (17, 21, 20)           # degrees each part of the spine rolls in

    def _crunch_seat(self, p):
        self.reset()
        self.trunk((0, 0, .54), -3 + 7 * p)
        for n, a in zip(('spine_01', 'spine_02', 'spine_03'), self.CRUNCH):
            self.turn(n, X, a * p)
        self.turn('neck_01', X, 2 + 8 * p)
        self.turn('head', X, 2 + 6 * p)
        self.feet((.17, -.40), 8, .3)

    def build_crunchmachine(self):
        self._crunch_seat(1)
        last = self.on_chest()
        self._crunch_seat(0)
        first = self.on_chest()
        turn = last @ first.inverted()                              # the point about which the chest turns on its way down
        a = math.atan2(turn[2][1], turn[1][1])
        y, z = turn.translation.y, turn.translation.z
        k = 1 / math.tan(a / 2)
        self.crunch_pivot = Vector((0, (y - k * z) / 2, (z + k * y) / 2))
        q, sh = self.crunch_pivot, self.head('upperarm_l')
        self.crunch_grip = Vector((.190, sh.y - .120, sh.z + .085))
        root, x = self.empty('lever'), .345
        g = self.crunch_grip - q                                    # everything on the lever is drawn from its pivot
        for sx in (-1, 1):
            self.rod(f'Hub {sx}', (sx * (x - .040), 0, 0), (sx * (x + .035), 0, 0), .046, 'steel', root, bevel=.006)
            self.rod(f'Hub cap {sx}', (sx * (x + .030), 0, 0), (sx * (x + .044), 0, 0), .028, 'accent', root, bevel=.004)
            self.box(f'Lever {sx}', (.036, .050, g.z + .10), (sx * x, .150, (g.z + .10) / 2 - .02), 'frame', parent=root, bevel=.008)
            self.box(f'Lever low {sx}', (.036, .185, .050), (sx * x, .0775, 0), 'frame', parent=root, bevel=.008)
            self.box(f'Lever top {sx}', (.036, .150 - g.y + .03, .040), (sx * x, (.150 + g.y) / 2, g.z), 'frame', parent=root, bevel=.008)
            self.rod(f'Lever grip {sx}', (sx * x, g.y, g.z), (sx * .125, g.y, g.z), .0175, 'rubber', root, bevel=.003)
            self.box(f'Post {sx}', (.050, .075, q.z - .035), (sx * x, q.y, (q.z - .035) / 2), 'frame', bevel=.008)
        self.box('Lever cross', (2 * x, .040, .040), (0, .150, g.z + .06), 'frame', parent=root, bevel=.008)
        co = self.torso()
        back = float(co[(abs(co[:, 0]) < .13) & (co[:, 2] > .62) & (co[:, 2] < .84), 1].max())
        self.box('Back pad', (.30, .075, .26), (0, back + .034, .74), 'pad', bevel=.026)      # it only holds the low back
        self.seat_pad(-.32, .12)
        self.tower('m', 0, .56, 180, 1.45)
        self.box('Pad arm', (.06, .505 - back - .06, .06), (0, (back + .06 + .505) / 2, .74), 'frame', bevel=.008)
        self._plate('Pad plate', .56, .74, -1)
        shin = self.head('foot_l').lerp(self.head('calf_l'), .30)
        self.rod('Shin roller', (-.27, shin.y - .100, shin.z), (.27, shin.y - .100, shin.z), .050, 'pad', bevel=.018)
        self.box('Roller post', (.05, .05, shin.z), (0, shin.y - .100, shin.z / 2), 'frame', bevel=.008)
        self.base(shin.y - .130, .56, (q.y, 2 * x + .05), (shin.y - .100, .16))

    def pose_crunchmachine(self, p):
        self._crunch_seat(p)
        total = sum(self.CRUNCH) + 7
        m = Matrix.Translation(self.crunch_pivot) @ Matrix.Rotation(rad(total * p), 4, 'X')
        self.moving['lever'].matrix_world = m
        r = self.on_chest().to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            g = self.crunch_grip - self.crunch_pivot
            self.hold(s, m @ Vector((sx * g.x, g.y, g.z)), X * sx, r @ Vector((0, .25, 1)), r @ Vector((sx * .22, -1, -.75)), .7)
        self.lift('m', .30 * p)

    # --- iso-lateral chest press -----------------------------------------------------------------------

    ISO_X, ISO_SIDE = .285, .470

    def _iso_seat(self):
        self._recline(78, .50, 8)
        self.feet((.22, -.44), 12, .5)

    def build_isochest(self):
        self._iso_seat()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        lean = -12
        sh, reach, co = self.head('upperarm_l'), self.reach('l', .985), self.torso()
        z = sh.z - .125                                             # the middle of the chest
        front = float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - z) < .05), 1].min())
        self.shrug(back=-14, lean=lean)
        sh = self.head('upperarm_l')
        up = .030                                                   # the arms end a little higher than they began
        far = math.sqrt(reach ** 2 - up ** 2 - (self.ISO_X - sh.x) ** 2)
        self.swing_arms(Vector((0, front - .018, z)), Vector((0, sh.y - far, sh.z + up)), self.ISO_X, self.ISO_SIDE, pz=sh.z + .74)
        q = self.pivot
        self._own_plates(self.ISO_SIDE - self.ISO_X, .26, .170)
        back, x = .60, self.ISO_SIDE - .062
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .075, q.z + .035), (sx * x, back, (q.z + .035) / 2), 'frame', bevel=.01)
            self.box(f'Arm beam {sx}', (.055, back - q.y + .06, .07), (sx * x, (back + q.y) / 2, q.z), 'frame', bevel=.01)
        self.box('Arm cross', (2 * x + .05, .07, .07), (0, back, q.z), 'frame', bevel=.01)
        self.box('Pad beam', (2 * x, .06, .06), (0, back, .92), 'frame', bevel=.01)
        self.box('Pad post', (.07, back - .26, .06), (0, (back + .26) / 2, .92), 'frame', bevel=.008)
        self.base(-.40, back, (-.30, .50), (back, 2 * x + .20))

    def pose_isochest(self, p):
        self._iso_seat()
        self.shrug(back=-14 * soft(p), lean=-12)
        at = self.swing_to(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.ISO_X, X * -sx, -Y, Vector((sx * .80, .45, -.55)), .85)

    # --- iso-lateral row -------------------------------------------------------------------------------

    def build_isorow(self):
        self._facing_pad()
        self.seat_pad(-.20, .16, .32)
        self.shrug(back=-10, up=2)
        sh, reach = self.head('upperarm_l'), self.reach('l', 1.02)
        low = sh.z - .205                                           # level with the lower chest
        a = Vector((0, sh.y + .02 - math.sqrt(reach ** 2 - (sh.z - low) ** 2 - (self.MROW_X - sh.x) ** 2), low))
        b = Vector((0, sh.y - .070, low + .005))
        self.swing_arms(a, b, self.MROW_X, self.MROW_SIDE, pz=self.MROW_HIGH, upright=True)
        self._own_plates(self.MROW_SIDE - self.MROW_X, .34, .165)
        self.chest_pad(.98, .40, -.84)
        q = self.pivot
        self.box('Main post', (.09, .09, q.z + .05), (0, -.86, (q.z + .05) / 2), 'frame', bevel=.01)
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, abs(q.y + .86) + .07, .07), (sx * (self.MROW_SIDE - .055), (q.y - .86) / 2, q.z), 'frame', bevel=.01)
        self.box('Arm cross', (2 * self.MROW_SIDE - .05, .07, .07), (0, -.86, q.z), 'frame', bevel=.01)
        self.base(-.86, .20, (.17, .56), (-.86, .70))
        for sx in (-1, 1):                                          # feet on a rest
            self.box(f'Foot rest {sx}', (.13, .24, .020), (sx * .27, -.36, .012), 'rubber', bevel=.006)

    def pose_isorow(self, p):
        self._facing_pad()
        self.shrug(back=-10 + 27 * soft(p), up=2 - 5 * p)
        at = self.swing_to(p)
        g = self.moving['lever_l'].matrix_world.to_3x3() @ Vector((0, math.cos(rad(self.GRIP_TILT)), math.sin(rad(self.GRIP_TILT))))
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.42 - .05 * p), .25 + .65 * p, -1 + .55 * p))
            self.hold(s, at + X * sx * self.MROW_X, g, -Y, pole, .9)

    # --- iso-lateral pulldown --------------------------------------------------------------------------

    def build_isopulldown(self):
        self.seat = .60
        self._pulldown_body(1)
        self.seat_pad(-.22, .16, .34)
        knee, co = self.head('calf_l'), self.torso()
        y = knee.y + .115
        tz = float(co[(abs(co[:, 1] - y) < .03) & (abs(abs(co[:, 0]) - .17) < .06), 2].max()) + .058
        self.rod('Thigh pad', (-.27, y, tz), (.27, y, tz), .062, 'pad', bevel=.02)
        self.rod('Pad axle', (-.30, y, tz), (.30, y, tz), .012, 'steel')
        sh, reach = self.head('upperarm_l'), self.reach('l', .988)
        a = Vector((0, sh.y - .150, 0))
        a.z = sh.z + math.sqrt(reach ** 2 - .150 ** 2 - (self.MPULL_X - sh.x) ** 2)
        self._pulldown_body(0)
        sh = self.head('upperarm_l')
        back = knee.y - .46
        self.swing_arms(a, Vector((0, sh.y - .165, sh.z + .010)), self.MPULL_X, self.MPULL_SIDE + .02, py=back - .02)
        q, out = self.pivot, self.MPULL_SIDE + .02 - self.MPULL_X
        for s, sx in (('l', 1), ('r', -1)):                         # its own weight on the far end of each arm
            self.box('Lever end ' + s, (.040, .38, .055), (sx * out, .17, 0), 'frame', parent=self.moving['lever_' + s], bevel=.008)
        self._own_plates(out, -.30 / self.arc_r, .165)
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .08, q.z + .05), (sx * (self.MPULL_SIDE - .040), q.y, (q.z + .05) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (2 * self.MPULL_SIDE - .06, .06, .06), (0, q.y, q.z - .16), 'frame', bevel=.01)
        self.box('Pad cross', (2 * self.MPULL_SIDE - .06, .06, .06), (0, q.y, tz), 'frame', bevel=.01)
        self.box('Pad arm', (.05, y - q.y, .05), (0, (y + q.y) / 2, tz), 'frame', bevel=.008)
        self.base(q.y, .22, (.20, .56), (q.y, 2 * self.MPULL_SIDE + .16))

    def pose_isopulldown(self, p):
        self._pulldown_body(raise_=(1 - p) ** 1.3)
        at = self.swing_to(p)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.75 - .20 * p), -.35 + .42 * p, -.6 - .25 * p))
            self.hold(s, at + X * sx * self.MPULL_X, X * -sx, Vector((-sx * .02, -.05, 1)), pole, .8)

    # --- biceps curl -----------------------------------------------------------------------------------

    def build_machinecurl(self):
        self.PREACH, self.PREACH_LEAN, self.PREACH_GRIP = 32, 9, .205
        self._preacher_bench()
        root, r = self._elbow_levers(self._preacher_arms(0))
        for sx in (-1, 1):
            self.rod(f'Lever turn {sx}', (sx * self.LEVER_X, -r, 0), (sx * .265, -r, 0), .0145, 'steel', root)
            self.rod(f'Lever grip {sx}', (sx * .275, -r, 0), (sx * .135, -r, 0), .0175, 'rubber', root, bevel=.003)
        self._stack_ahead()

    def pose_machinecurl(self, p):
        self._preacher_body()
        self._turn_lever(self._preacher_arms(p))
        self.lift('m', .30 * p)

    # --- preacher curl ---------------------------------------------------------------------------------

    def build_preachermachine(self):
        self._preacher_bench()
        root, r = self._elbow_levers(self._preacher_arms(0))
        self.rod('Lever bar', (-self.LEVER_X, -r, 0), (self.LEVER_X, -r, 0), .0150, 'steel', root)
        x, y = self.LEVER_X, -r * .80
        for sx in (-1, 1):                                          # plates on pegs near the hands
            self.rod(f'Peg {sx}', (sx * x, y, 0), (sx * (x + .175), y, 0), .022, 'steel', root, bevel=.003)
            first = len(self.gear)
            self.rubber_disc(f'Plate {sx}', sx * (x + .040), sx * (x + .090), .135, root)
            self.rubber_disc(f'Small plate {sx}', sx * (x + .094), sx * (x + .134), .105, root)
            for o, _ in self.gear[first:]:
                o.location = (0, y, 0)

    def pose_preachermachine(self, p):
        self._preacher_body()
        self._turn_lever(self._preacher_arms(p))

    # --- triceps extension -----------------------------------------------------------------------------

    def _pushing_arms(self, p):
        """Upper arms on the pad, thumbs up, from folded to nearly straight."""
        g = rad(self.PREACH)
        q = -g + rad(118 - 108 * p)
        e = Vector((0, -math.cos(q), math.sin(q)))
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm_to(s, self.PREACH_GRIP, Vector((sx * .03, -math.cos(g), -math.sin(g))), e, self._index_side(e))
        return Vector((0, at.y, at.z))

    def build_triextension(self):
        self.PREACH, self.PREACH_LEAN, self.PREACH_GRIP = 26, 7, .190
        self._preacher_bench()
        root, r = self._elbow_levers(self._pushing_arms(0))
        x, g = self.LEVER_X, self.PREACH_GRIP
        for sx in (-1, 1):
            self.rod(f'Lever turn {sx}', (sx * x, -r, -.085), (sx * g, -r, -.085), .0145, 'steel', root)
            self.rod(f'Lever drop {sx}', (sx * x, -r, -.085), (sx * x, -r, 0), .0145, 'steel', root)
            self.rod(f'Lever grip {sx}', (sx * g, -r, -.095), (sx * g, -r, .075), .0175, 'rubber', root, bevel=.003)
        self._stack_ahead()

    def pose_triextension(self, p):
        self._preacher_body()
        self._turn_lever(self._pushing_arms(p))
        self.lift('m', .30 * p)

    # --- hip thrust ------------------------------------------------------------------------------------

    def build_thrustmachine(self):
        self._thrust_shape()
        r, top, y = .060, self.pad_top, self.edge.y
        self.rod('Back pad', (-.30, y + .075, top - .075), (.30, y + .075, top - .075), .075, 'pad', bevel=.022)
        ends = []
        for p in (0, 1):
            self._thrust_body(p)
            ends.append(self._on_hips(r))
        a, b = ends
        py = y + .110                                               # the lever turns under the back pad, as far from the first as from the last place of the hips
        z = ((b.z ** 2 - a.z ** 2) + (b.y - py) ** 2 - (a.y - py) ** 2) / (2 * (b.z - a.z))
        self.pivot = Vector((0, py, z))
        self.roll_r = (a - self.pivot).length
        q, lever, x = self.pivot, self.empty('lever'), .515
        n = -self.roll_r
        self.rod('Hip roller', (-.235, n, 0), (.235, n, 0), r, 'pad', lever, bevel=.018)
        self.rod('Hip axle', (-x, n, 0), (x, n, 0), .0165, 'steel', lever)
        for sx in (-1, 1):
            self.rod(f'Hip grip {sx}', (sx * .265, n, 0), (sx * .385, n, 0), .0185, 'rubber', lever, bevel=.003)
            self.box(f'Lever {sx}', (.036, self.roll_r + .05, .055), (sx * x, n / 2, 0), 'frame', parent=lever, bevel=.008)
            self.rod(f'Lever hub {sx}', (sx * (x - .030), 0, 0), (sx * (x + .035), 0, 0), .046, 'steel', lever, bevel=.006)
            self.rod(f'Lever cap {sx}', (sx * (x + .030), 0, 0), (sx * (x + .044), 0, 0), .028, 'accent', lever, bevel=.004)
            self.box(f'Post {sx}', (.055, .075, z + .035), (sx * (x + .062), q.y, (z + .035) / 2), 'frame', bevel=.008)
        self.box('Post foot', (2 * x + .19, .08, .05), (0, q.y, .025), 'frame', bevel=.01)
        self.box('Pad post', (.09, .07, top - .10), (0, y + .110, (top - .10) / 2), 'frame', bevel=.008)
        self.tower('m', 0, 1.02, 180, 1.36)
        foot = self.heels - .085
        self.box('Foot plate', (.62, .42, .012), (0, foot, .006), 'rubber', bevel=.004)
        self.base(foot - .24, 1.02, (foot - .24, .62))

    def pose_thrustmachine(self, p):
        self._thrust_body(p)
        v = self._on_hips(.060) - self.pivot
        a = math.atan2(v.z, -v.y)
        self.moving['lever'].matrix_world = Matrix.Translation(self.pivot) @ Matrix.Rotation(-a, 4, 'X')
        at = self.pivot + Vector((0, -math.cos(a), math.sin(a))) * self.roll_r
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * .325, X * -sx, Vector((0, -1, -.35)), Vector((sx * 1, .3, -.35)), .5)
        if p == 0:
            self.roll0 = at.z
        self.lift('m', max(at.z - getattr(self, 'roll0', at.z), 0))

    # --- glute kickback --------------------------------------------------------------------------------

    MACHINE_LEAN, ROLLER = 24, .315                                 # of the trunk, and how far below the hip joint the roller sits

    def _machine_body(self, p):
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z + self.FLOOR
        shin, thigh = rad(6), rad(13)
        self.trunk((0, -a * math.sin(shin) + c * math.sin(thigh), z0 + a * math.cos(shin) + c * math.cos(thigh) - .002), self.MACHINE_LEAN)
        self.turn('neck_01', X, -.25 * self.MACHINE_LEAN)
        self.turn('head', X, -.30 * self.MACHINE_LEAN)
        self.leg('r', Vector((-.085, 0, z0)), Vector((-.03, -1, 0)), 0, 4)
        back = -58 + 72 * p                                         # of the thigh from vertical, + is behind the body
        way = lambda q: Vector((0, math.sin(rad(q)), -math.cos(rad(q))))
        bend = 62 - 24 * p
        ankle = self.head('thigh_l') + way(back) * c + way(back + bend) * a + X * .010
        self.leg('l', ankle, Vector((.03, -math.cos(rad(back)), -math.sin(rad(back)))), back + bend - 8, 3)
        return back

    FLOOR = .060                    # the standing foot is on a small platform

    def build_kickmachine(self):
        co = np.array([v.co for v in self.body.data.vertices])
        hip = self.rig.data.bones['thigh_l'].head_local
        z = hip.z - self.ROLLER
        r = .052
        behind = float(co[(abs(co[:, 2] - z) < .03) & (co[:, 0] > .02) & (co[:, 0] < .22), 1].max()) - hip.y + r - .006
        self._machine_body(0)
        q = self.head('thigh_l')
        root, x = self.empty('lever'), .330
        self.kick_pivot = Vector((0, q.y, q.z))
        self.rod('Kick roller', (.010, behind, -self.ROLLER), (.215, behind, -self.ROLLER), r, 'pad', root, bevel=.016)
        self.rod('Kick axle', (.0, behind, -self.ROLLER), (x, behind, -self.ROLLER), .0165, 'steel', root)
        self.rod('Lever', (x, 0, 0), (x, behind, -self.ROLLER), .021, 'frame', root, bevel=.004)
        self.rod('Lever hub', (x - .028, 0, 0), (x + .045, 0, 0), .046, 'steel', root, bevel=.006)
        self.rod('Lever cap', (x + .040, 0, 0), (x + .054, 0, 0), .028, 'accent', root, bevel=.004)
        front = -.70
        self.tower('m', 0, front, 0, 1.62)
        self.box('Hip beam', (.050, q.y - front, .070), (x + .070, (q.y + front) / 2, q.z), 'frame', bevel=.01)
        self.box('Hip cross', (x + .095, .070, .070), ((x + .095) / 2, front - .02, q.z), 'frame', bevel=.01)
        body = self.torso()                                         # a pad for the chest, sloping like the trunk
        g = rad(self.MACHINE_LEAN)
        u, n = Vector((0, -math.sin(g), math.cos(g))), Vector((0, -math.cos(g), -math.sin(g)))
        rel = body - np.array(self.kick_pivot)
        up, out = rel @ np.array(u), rel @ np.array(n)
        off = float(out[(abs(body[:, 0]) < .13) & (up > .20) & (up < .44)].max())
        mid = self.kick_pivot + u * .33 + n * (off + .030)
        mid.x = 0
        self.box('Chest pad', (.27, .075, .27), mid, 'pad', self.MACHINE_LEAN, bevel=.026)
        self.box('Chest arm', (.06, mid.y - front, .06), (0, (mid.y - .03 + front) / 2, mid.z - .02), 'frame', bevel=.008)
        self.stay_at = Vector((.215, mid.y - .165, mid.z - .02))
        self.rod('Hold', (-.29, self.stay_at.y, self.stay_at.z), (.29, self.stay_at.y, self.stay_at.z), .0170, 'rubber', bevel=.003)
        self.box('Platform', (.50, .44, self.FLOOR), (-.06, -.055, self.FLOOR / 2), 'frame', bevel=.008)
        self.box('Floor rail', (.08, -front - .20, .055), (0, (front - .20) / 2, .0275), 'frame', bevel=.01)

    def pose_kickmachine(self, p):
        back = self._machine_body(p)
        self.moving['lever'].matrix_world = Matrix.Translation(self.kick_pivot) @ Matrix.Rotation(rad(back), 4, 'X')
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.stay_at.x, *self.stay_at.yz)), X * -sx, Vector((0, -1, .1)), Vector((sx * .7, .25, -1)), .8)
        self.lift('m', .32 * p)

    # --- decline chest press ---------------------------------------------------------------------------

    def build_machinedecline(self):
        self._press_seat()
        self.back_pad(.04, .84)
        self.seat_pad(-.34, .10)
        self.ROW_X, self.ROW_SIDE = .265, .440
        sh, reach, co = self.head('upperarm_l'), self.reach('l', .985), self.torso()
        z = sh.z - .190                                             # level with the lower chest
        front = float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - z) < .04), 1].min())
        self.shrug(back=-13, up=-5, lean=-8)
        sh, down = self.head('upperarm_l'), rad(31)                 # forward and down
        flat = math.sqrt(reach ** 2 - (self.ROW_X - sh.x) ** 2)
        self._low_levers(Vector((0, front - .020, z)), Vector((0, sh.y - flat * math.cos(down), sh.z - flat * math.sin(down))), across=True)
        self.tower('m', 0, .46, 180, 1.50)
        self.box('Pad post', (.07, .20, .06), (0, .33, .95), 'frame', bevel=.008)
        self.base(-.40, .46, (-.30, 2 * self.ROW_SIDE + .06), (.36, 2 * self.ROW_SIDE + .06))

    def pose_machinedecline(self, p):
        self._press_seat()
        self.shrug(back=-13 * soft(p), up=-5 * soft(p), lean=-8)
        at, _ = self._lever_at(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.ROW_X, X * -sx, Vector((0, -1, -.35)), Vector((sx * .85, .45, -.30)), .85)
        self.lift('m', .32 * p)

    # --- pullover --------------------------------------------------------------------------------------

    OVER = (163, 27, 58)            # upper arms from hanging, at the start and at the end; how far the elbows are bent

    def _over_arms(self, a):
        d, e = (Vector((0, -math.sin(rad(v)), -math.cos(rad(v)))) for v in (a, a + self.OVER[2]))
        return [self.arm_to(s, .165, d + X * sx * .06, e, X * -sx) for s, sx in (('l', 1), ('r', -1))][0]

    def build_pullovermachine(self):
        self._press_seat()
        self.back_pad(.04, .66)
        self.seat_pad(-.30, .10)
        at = self._over_arms(0)
        self.over = self.head('upperarm_l').copy()
        v = at - self.over
        root, out = self.empty('lever'), .355
        for sx in (-1, 1):
            self.rod(f'Hub {sx}', (sx * (out - .045), 0, 0), (sx * (out + .055), 0, 0), .045, 'steel', root, bevel=.006)
            self.box(f'Arm {sx}', (.040, .055, .33), (sx * out, .045, -.150), 'frame', -14, root, bevel=.008)
            self.rod(f'Elbow pad {sx}', (sx * .150, .098, -.285), (sx * .330, .098, -.285), .042, 'pad', root, bevel=.012)
            self.rod(f'Strut {sx}', (sx * out, .080, -.300), (sx * .330, v.y, v.z), .0165, 'steel', root, seg=16)
        self.rod('Hand bar', (-.340, v.y, v.z), (.340, v.y, v.z), .0165, 'rubber', root, bevel=.003)
        z, back = self.over.z, .66
        for sx in (-1, 1):
            self.box(f'Arm beam {sx}', (.055, back - self.over.y + .06, .07), (sx * (out + .075), (back + self.over.y) / 2, z), 'frame', bevel=.01)
            self.box(f'Arm post {sx}', (.055, .075, z + .035), (sx * (out + .075), back, (z + .035) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (2 * out + .15, .06, .06), (0, back, z - .20), 'frame', bevel=.01)
        self.box('Pad post', (.07, back - .20, .06), (0, (back + .20) / 2, z - .20), 'frame', bevel=.008)
        self.base(-.30, back, (-.24, .50), (back, 2 * out + .30))
        self.tower('m', 0, back + .22, 0, 1.66)
        self.pose_pullovermachine(0)

    def pose_pullovermachine(self, p):
        self._press_seat()
        a = self.OVER[0] + (self.OVER[1] - self.OVER[0]) * p
        self._over_arms(a)
        self.moving['lever'].matrix_world = Matrix.Translation((0, self.over.y, self.over.z)) @ Matrix.Rotation(rad(-a), 4, 'X')
        self.lift('m', .40 * p)

    # --- shrug -----------------------------------------------------------------------------------------

    def _shrug_side(self, p):
        self._stand(2)
        self.shrug(up=-5 + 31 * p, back=3)

    def build_shrugmachine(self):
        self.GRIP_TILT, x = 0, .300
        spots = []
        for p in (0, 1):
            self._shrug_side(p)
            sh, r = self.head('upperarm_l'), self.reach('l', .994)
            spots.append(Vector((0, -.015, sh.z - math.sqrt(r * r - (x - sh.x) ** 2 - (sh.y + .015) ** 2))))
        self.swing_arms(*spots, x, .395, py=1.02, upright=True)
        self._own_plates(.095, .46, .185)
        q = self.pivot
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .08, q.z + .04), (sx * .335, q.y, (q.z + .04) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (.72, .06, .06), (0, q.y, q.z - .14), 'frame', bevel=.01)
        self.box('Foot plate', (.80, .56, .018), (0, -.06, -.009), 'frame', bevel=.004)
        for sx in (-1, 1):
            self.box(f'Floor side {sx}', (.06, .92, .05), (sx * .335, .64, .025), 'frame', bevel=.01)
        self.box('Floor cross', (.80, .08, .05), (0, q.y + .10, .025), 'frame', bevel=.01)

    def pose_shrugmachine(self, p):
        self._shrug_side(p)
        at = self.swing_to(p)
        way = (at - self.pivot).normalized()
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.arc_x, way, -Z, Vector((sx * .5, 1, .1)), 1.0)

    # --- seated dip ------------------------------------------------------------------------------------

    def _dip_seat(self, p):
        self._press_seat()
        self.shrug(up=6 - 11 * p, back=8 - 6 * p, lean=-8)

    def build_dipmachine(self):
        self.GRIP_TILT, x = 0, .290
        self._dip_seat(0)
        self.back_pad(.04, .74)
        self.seat_pad(-.32, .10)
        sh = self.head('upperarm_l')
        a = Vector((0, sh.y - .055, sh.z - .235))
        self._dip_seat(1)
        sh, r = self.head('upperarm_l'), self.reach('l', .990)
        b = Vector((0, sh.y - .150, 0))
        b.z = sh.z - math.sqrt(r * r - (b.y - sh.y) ** 2 - (x - sh.x) ** 2)
        self.swing_arms(a, b, x, .400, py=.74, upright=True)
        q, back = self.pivot, .74
        for sx in (-1, 1):
            self.box(f'Arm post {sx}', (.055, .08, q.z + .05), (sx * .340, back, (q.z + .05) / 2), 'frame', bevel=.01)
        self.box('Arm cross', (.74, .06, .06), (0, back, q.z - .13), 'frame', bevel=.01)
        self.box('Pad post', (.07, back - .24, .06), (0, (back + .24) / 2, q.z - .13), 'frame', bevel=.008)
        self.base(-.32, back, (-.26, .50), (back, .86))
        self.tower('m', 0, back + .20, 0, 1.55)
        self.pose_dipmachine(0)

    def pose_dipmachine(self, p):
        self._dip_seat(p)
        at = self.swing_to(p)
        way = (at - self.pivot).normalized()
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.arc_x, way, -Z, Vector((sx * .22, 1, .10)), .8)
        self.lift('m', .30 * p)

    # --- pendulum squat --------------------------------------------------------------------------------

    def build_pendulumsquat(self):
        self._swing_machine(-27, 13, (1.02, -.05), -17, 112, .42, True)

    def pose_pendulumsquat(self, p):
        self._pose_swing(p)

    # --- belt squat ------------------------------------------------------------------------------------

    DECK = .15

    def _on_boxes(self, p):
        """A squat on two low boxes with a gap between them."""
        self._squat_body(p)
        hip = (self.head('thigh_l') + self.head('thigh_r')) / 2 + Z * self.DECK
        self.trunk(hip, self.lean)
        self.turn('neck_01', X, -.22 * self.lean)
        self.turn('head', X, -.28 * self.lean)
        t = rad(self.TOE)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * self.STANCE, 0, self.DECK + self.rig.data.bones['foot_l'].head_local.z)), Vector((sx * math.sin(t), -math.cos(t), 0)), 0, self.TOE)

    def build_beltsquat(self):
        self.STANCE, self.TOE, self.UPRIGHT, self.SQUAT_BENT = .225, 18, (4, 0), (29, 90)
        self.bar_rest = Vector((0, -.105, 1.30))                    # upright: the load hangs from the hips
        self._belt_ring()
        y, h = -.045, self.DECK
        self.tower('m', 0, -1.10, 0, 1.52)
        for sx in (-1, 1):
            self.box(f'Deck {sx}', (.30, .62, h - .010), (sx * .245, y - .02, (h - .010) / 2), 'frame', bevel=.012)
            self.box(f'Deck grip {sx}', (.27, .58, .010), (sx * .245, y - .02, h - .005), 'rubber', bevel=.004)
            self.rod(f'Hold arm {sx}', (sx * .185, -1.07, 1.10), (sx * .185, -.42, 1.12), .0150, 'steel', seg=14)
        self.box('Floor rail', (.10, .62, .055), (0, -.72, .0275), 'frame', bevel=.01)
        self.box('Deck tie', (.30, .56, .030), (0, y - .02, .015), 'frame', bevel=.008)
        self.rod('Hold', (-.30, -.42, 1.12), (.30, -.42, 1.12), .0165, 'rubber', bevel=.002)
        self.belt_hold = Vector((.235, -.42, 1.12))
        low = Vector((0, y, .085))
        self.rod('Pulley', low - X * .013, low + X * .013, .045, 'rubber', bevel=.004)
        for sx in (-1, 1):
            self.box(f'Cheek {sx}', (.010, .070, .080), low + X * sx * .022 - Z * .012, 'steel', bevel=.003)
        self.rod('Hook', (0, 0, -.022), (0, 0, .022), .013, 'steel', self.empty('hook'), seg=14, bevel=.004)
        self.cables = []
        self.chains = [self.thread(f'Chain {sx}', .0058, 'steel') for sx in (-1, 1)]
        self.columns = {'m': [low + Z * .040, self.thread('Cable m', .0050, 'cable'), None]}
        self.pose_beltsquat(1)

    def pose_beltsquat(self, p):
        self._on_boxes(p)
        belt = self.on_chest('pelvis')
        self.moving['belt'].matrix_world = belt
        rings = [belt @ v for v in self.rings]
        mid, low = (rings[0] + rings[1]) / 2, self.columns['m'][0]
        hook = mid + (low - mid).normalized() * .200
        for c, v in zip(self.chains, rings):
            self.stretch(c, v, hook)
        m = (low - hook).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        m.translation = hook
        self.moving['hook'].matrix_world = m
        self.tow('m', hook)
        self.shrug(back=-4, lean=self.lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.belt_hold.x, *self.belt_hold.yz)), X * -sx, Vector((0, -1, .1)), Vector((sx * .75, .45, -.8)), .8)

    # --- v-squat ---------------------------------------------------------------------------------------

    def build_vsquat(self):
        self._swing_machine(-13, 4, (.95, .20), -8, 101, .34)

    def pose_vsquat(self, p):
        self._pose_swing(p)

    # --- horizontal leg press --------------------------------------------------------------------------

    def _level_ankle(self, p):
        far = self._far(100 - 88 * p)
        g, off = rad(5), .070
        along, over = Vector((0, -math.cos(g), math.sin(g))), Vector((0, math.sin(g), math.cos(g)))
        return Vector((0, 0, self.seat)) + along * math.sqrt(far ** 2 - off ** 2) + over * off, along, over

    def _level_body(self, p):
        self._recline(64, .46, 10)
        at = self._level_ankle(p)[0]
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, at + X * sx * .150, Vector((sx * .22, 0, 1)), -(90 + 5))
        return at

    def build_levelpress(self):
        self._level_body(0)
        self.back_pad(.02, .80, wide=.34)
        top = self.seat_pad(-.18, .10)
        self.side_grips(-.02, top + .02, .270)
        self.seat_top = top
        at, along, over = self._level_ankle(0)
        sole = self.rig.data.bones['foot_l'].head_local.z
        o = at + along * (sole + .002) + over * .045
        sled, tilt = self.empty('sled'), -(90 + 5)
        self.box('Foot plate', (.62, .40, .032), o + along * .016, 'frame', tilt, sled, bevel=.010)
        self.box('Foot grip', (.56, .34, .006), o - along * .001, 'rubber', tilt, sled, bevel=.002)
        self.box('Plate post', (.10, .07, o.z - .14), (0, o.y - .065, (o.z + .14) / 2 - .02), 'frame', parent=sled, bevel=.010)
        self.box('Carriage', (.44, .26, .07), (0, o.y - .07, .165), 'frame', parent=sled, bevel=.012)
        front, near = -1.58, o.y + .16
        for sx in (-1, 1):
            self.rod(f'Rail {sx}', (sx * .17, near, .165), (sx * .17, front + .05, .165), .020, 'steel', bevel=.004)
        self.box('Rail end', (.42, .05, .19), (0, near, .095), 'frame', bevel=.010)
        self.tower('m', 0, front, 0, 1.40)
        self.base(front, .34, (.30, .60), (near, .52))
        q = self._behind(.52, .12)
        self._beam('Back post', (0, .34, .05), q, .07, .07)

    def pose_levelpress(self, p):
        at = self._level_body(p)
        self.moving['sled'].matrix_world = Matrix.Translation(at - self._level_ankle(0)[0])
        self.hold_on()
        self.lift('m', .38 * p)

    # --- standing leg curl -----------------------------------------------------------------------------

    def _one_curls(self, flex):
        """The right leg stands on a low plate, the left thigh stays upright and only its lower leg moves."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0, lean = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z + .070, 13
        shin, thigh = rad(4), rad(9)
        self.trunk((0, -a * math.sin(shin) + c * math.sin(thigh), z0 + a * math.cos(shin) + c * math.cos(thigh) - .002), lean)
        self.turn('neck_01', X, -.25 * lean)
        self.turn('head', X, -.30 * lean)
        self.leg('r', Vector((-.085, 0, z0)), Vector((-.03, -1, 0)), 0, 4)
        way = lambda q: Vector((0, math.sin(rad(q)), -math.cos(rad(q))))
        knee = self.head('thigh_l') + way(-3) * c + X * .008
        ankle = knee + way(flex - 3) * a * .9995
        self.leg('l', ankle, knee - (self.head('thigh_l') + ankle) / 2 - Y * .02, flex - 3 + 12, 3)
        self.curl_at = knee
        return flex - 3

    def build_standingcurl(self):
        q = rad(self._one_curls(6))
        co, k = self.torso(), self.curl_at.copy()
        u, n = np.array((0, math.sin(q), -math.cos(q))), np.array((0, math.cos(q), math.sin(q)))
        v = co - np.array(k)
        down = self.rig.data.bones['calf_l'].length - .075
        off = float((v[(abs(v @ u - down) < .035) & (abs(v[:, 0]) < .10)] @ n).max()) + .046
        root, x = self.empty('lever'), .215
        self.rod('Roller', (-.085, off, -down), (.115, off, -down), .050, 'pad', root, bevel=.016)
        self.rod('Roller axle', (-.02, off, -down), (x, off, -down), .013, 'steel', root)
        self._beam('Lever', (x, 0, 0), (x, off, -down), .030, .045, 'frame', root)
        self.rod('Lever hub', (x - .035, 0, 0), (x + .045, 0, 0), .046, 'steel', root, bevel=.006)
        self.rod('Lever cap', (x + .040, 0, 0), (x + .054, 0, 0), .028, 'accent', root, bevel=.004)
        front, z = -.72, k.z + .125
        near = (abs(co[:, 2] - z) < .06) & (abs(co[:, 0] - k.x) < .06)
        y = float(co[near, 1].min()) - .034
        self.box('Thigh pad', (.21, .075, .20), (k.x, y, z), 'pad', bevel=.026)
        self.box('Thigh arm', (.06, y - front - .02, .06), (k.x, (y + front) / 2 - .02, z), 'frame', bevel=.008)
        self.tower('m', 0, front - .05, 0, 1.62)
        self.box('Hub beam', (.040, k.y - front + .03, .060), (x + .075 + k.x, (k.y + front) / 2, k.z), 'frame', bevel=.01)
        a, b = .165, x + .095 + k.x                                 # from the upright outward, clear of the pin
        self.box('Hub cross', (b - a, .060, .060), ((a + b) / 2, front - .02, k.z), 'frame', bevel=.01)
        self.curl_hold = Vector((.215, -.43, 1.17))
        for sx in (-1, 1):
            self.rod(f'Hold arm {sx}', (sx * .185, front - .02, 1.12), (sx * .185, self.curl_hold.y, self.curl_hold.z), .0130, 'steel', seg=14)
        self.rod('Hold', (-.29, *self.curl_hold.yz), (.29, *self.curl_hold.yz), .0170, 'rubber', bevel=.003)
        self.box('Platform', (.22, .42, .070), (-.110, -.055, .035), 'frame', bevel=.008)
        self.box('Floor rail', (.08, -front - .20, .055), (-.10, (front - .20) / 2, .0275), 'frame', bevel=.01)

    def pose_standingcurl(self, p):
        q = self._one_curls(6 + 104 * p)
        self.moving['lever'].matrix_world = Matrix.Translation(self.curl_at) @ Matrix.Rotation(rad(q), 4, 'X')
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.curl_hold.x, *self.curl_hold.yz)), X * -sx, Vector((0, -1, .1)), Vector((sx * .6, .25, -1)), .8)
        self.lift('m', .34 * p)

    # --- reverse hyperextension ------------------------------------------------------------------------

    def _prone_high(self, q):
        """Belly on a high bench, the hips at its end; the legs point `q` degrees behind straight down."""
        self.reset()
        self.trunk((0, 0, self.hyper_high), 90)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -10)
        self.shrug(back=-4, up=4, lean=90)
        b = self.rig.data.bones
        long = (b['thigh_l'].length + b['calf_l'].length) * .994
        way = Vector((0, math.sin(rad(q)), -math.cos(rad(q))))
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.head(f'thigh_{s}') + way * long, Vector((sx * .05, -math.cos(rad(q)), -math.sin(rad(q)))), q + 24, 3)

    def build_reversehyper(self):
        self.hyper_high = 1.07
        self._prone_high(0)
        co, b, h = self.torso(), self.rig.data.bones, self.hyper_high
        sh = self.head('upperarm_l')
        y0, y1 = sh.y - .02, -.180                               # the thighs hang free in front of the end of the pad
        top = float(co[(abs(co[:, 0]) < .14) & (co[:, 1] < -.045) & (co[:, 1] > sh.y + .04) & (co[:, 2] > h - .22), 2].min()) + .010
        self.box('Bench pad', (.38, y1 - y0, .085), (0, (y0 + y1) / 2, top - .0425), 'pad', bevel=.030)
        self.box('Bench plate', (.34, y1 - y0 - .06, .030), (0, (y0 + y1) / 2, top - .098), 'frame', bevel=.006)
        down, x = b['thigh_l'].length + b['calf_l'].length - .075, .285
        near = (abs(co[:, 2] - (h - down)) < .035) & (co[:, 1] > -.12)
        off = float(co[near, 1].max()) + .046
        root, foot = self.empty('lever'), y0 - .06
        self.rod('Roller', (-.20, off, -down), (.20, off, -down), .050, 'pad', root, bevel=.016)
        self.rod('Roller axle', (-x, off, -down), (x, off, -down), .013, 'steel', root)
        for sx in (-1, 1):
            self.rod(f'Hub {sx}', (sx * (x - .035), 0, 0), (sx * (x + .035), 0, 0), .044, 'steel', root, bevel=.006)
            self.rod(f'Hub cap {sx}', (sx * (x + .030), 0, 0), (sx * (x + .044), 0, 0), .026, 'accent', root, bevel=.004)
            self._beam(f'Lever {sx}', (sx * x, 0, 0), (sx * x, off, -down - .02), .035, .050, 'frame', root)
            # the post leans forward: straight down it would stand in the way of the roller
            self._beam(f'Post {sx}', (sx * .230, .010, h + .03), (sx * .230, foot, .04), .055, .075)
            self.box(f'Front post {sx}', (.055, .070, top - .11), (sx * .185, y0 + .09, (top - .11) / 2), 'frame', bevel=.010)
            self._beam(f'Bench beam {sx}', (sx * .207, .010 + (foot - .010) * (h - top + .18) / (h - .01), top - .15), (sx * .207, y0 + .09, top - .15), .035, .05)
            self.box(f'Floor side {sx}', (.06, .36 - y0, .05), (sx * .230, (y0 + .32) / 2, .025), 'frame', bevel=.01)
        self.box('Floor front', (.56, .07, .05), (0, y0 + .05, .025), 'frame', bevel=.01)
        self.discs(root, x + .045, off * .62, -down * .62, .150)
        self.side_grips(sh.y + .06, top - .40, .290)
        for sx in (-1, 1):
            self.rod(f'Grip post {sx}', (sx * .200, y0 + .09, top - .46), (sx * .290, sh.y + .10, top - .40), .012, 'steel', seg=12)

    def pose_reversehyper(self, p):
        q = -14 + 102 * p
        self._prone_high(q)
        self.hold_on()
        self.moving['lever'].matrix_world = Matrix.Translation((0, 0, self.hyper_high)) @ Matrix.Rotation(rad(q), 4, 'X')

    # --- glute-ham raise -------------------------------------------------------------------------------

    GHR = (3, 87)

    def build_gluteham(self):
        k = self.ghr_knee = Vector((0, .06, .800))
        self._knee_fall(self.GHR[1], k, .105, 92)
        co = self.torso()
        z = float(co[(co[:, 1] < k.y - .03) & (co[:, 1] > k.y - .24) & (abs(co[:, 0]) < .18), 2].min())
        for sx in (-1, 1):
            self.box(f'Knee pad {sx}', (.180, .270, .110), (sx * .100, k.y - .135, z - .046), 'pad', bevel=.045)
        self.box('Pad plate', (.36, .20, .030), (0, k.y - .135, z - .112), 'frame', bevel=.008)
        y = self.head('foot_l').y
        sole = max(float(positions(o)[:, 1].max()) for o in self.shoes)
        self.box('Foot plate', (.46, .030, .36), (0, sole + .016, k.z - .055), 'frame', bevel=.010)
        self.box('Foot grip', (.42, .006, .32), (0, sole + .001, k.z - .055), 'rubber', bevel=.002)
        on = abs(co[:, 1] - (y - .075)) < .03
        for i, (edge, side) in enumerate(((float(co[on, 2].max()), 1), (float(co[on, 2].min()), -1))):
            q = Vector((0, y - .075, edge + side * .040))
            self.rod(f'Roller {i}', q - X * .20, q + X * .20, .042, 'pad', bevel=.014)
            self.rod(f'Roller axle {i}', q - X * .225, q + X * .225, .012, 'steel')
            for sx in (-1, 1):
                self.box(f'Roller arm {i}{sx}', (.022, sole - q.y, .036), (sx * .222, (sole + q.y) / 2, q.z), 'frame', bevel=.006)
        for sx in (-1, 1):
            self._beam(f'Side beam {sx}', (sx * .205, k.y - .22, z - .135), (sx * .205, sole + .03, k.z - .215), .045, .055)
        self.box('Front post', (.08, .08, z - .12), (0, k.y - .15, (z - .12) / 2), 'frame', bevel=.010)
        self.box('Rear post', (.08, .08, k.z - .20), (0, sole + .02, (k.z - .20) / 2), 'frame', bevel=.010)
        self.box('Rear cross', (.44, .06, .05), (0, sole + .02, k.z - .215), 'frame', bevel=.010)
        self.box('Floor rail', (.08, sole + .30 - k.y, .055), (0, (sole + k.y - .14) / 2, .0275), 'frame', bevel=.010)
        self.box('Floor front', (.62, .08, .05), (0, k.y - .20, .025), 'frame', bevel=.010)
        self.box('Floor back', (.62, .08, .05), (0, sole + .08, .025), 'frame', bevel=.010)

    def pose_gluteham(self, p):
        lean = self.GHR[0] + (self.GHR[1] - self.GHR[0]) * p
        self._knee_fall(lean, self.ghr_knee, .105, 92)
        self.shrug(back=-10, lean=lean)
        self._hands_on_ribs()

    # --- torso rotation --------------------------------------------------------------------------------

    MACHINE_TWIST = (12, 14, 13)

    def _twist_seat(self, way):
        self.reset()
        self.trunk((0, 0, .54), -2)
        for n, a in zip(('spine_01', 'spine_02', 'spine_03'), self.MACHINE_TWIST):
            self.turn(n, Z, a * way)
        self.feet((.150, -.40), 8, .1)

    def build_torsomachine(self):
        self._twist_seat(0)
        co, sh = self.torso(), self.head('upperarm_l')
        back = float(co[(abs(co[:, 0]) < .13) & (co[:, 2] > .86) & (co[:, 2] < 1.12), 1].max())
        y0 = self.twist_y = (self.pb('spine_01').head.y + self.pb('spine_03').tail.y) / 2
        g = self.twist_grip = Vector((.225, sh.y - .270, sh.z - .175))
        root, top, x = self.empty('yoke'), 1.56, .400
        rel = lambda x, y, z: (x, y - y0, z)
        self.box('Back pad', (.30, .070, .28), rel(0, back + .031, .99), 'pad', parent=root, bevel=.026)
        self.box('Yoke cross', (2 * x + .045, .045, .050), rel(0, back + .090, .99), 'frame', parent=root, bevel=.008)
        self.box('Yoke column', (.055, .045, top - .99), rel(0, back + .090, (top + .99) / 2), 'frame', parent=root, bevel=.008)
        self.box('Yoke arm', (.055, back + .112 - y0 + .03, .045), rel(0, (back + .112 + y0 - .03) / 2, top - .022), 'frame', parent=root, bevel=.008)
        self.rod('Yoke hub', rel(0, y0, top - .050), rel(0, y0, top + .050), .040, 'steel', root, bevel=.006)
        for sx in (-1, 1):
            low = g.z - .125                                        # well below the forearms
            self.box(f'Side arm {sx}', (.040, back + .090 - g.y + .02, .040), rel(sx * x, (back + .090 + g.y - .02) / 2, low), 'frame', parent=root, bevel=.008)
            self.box(f'Side rise {sx}', (.040, .040, abs(.99 - low) + .04), rel(sx * x, back + .090, (.99 + low) / 2), 'frame', parent=root, bevel=.008)
            self.rod(f'Side foot {sx}', rel(sx * x, g.y, low), rel(sx * g.x, g.y, low), .015, 'steel', root)
            self.rod(f'Side grip {sx}', rel(sx * g.x, g.y, low - .012), rel(sx * g.x, g.y, g.z + .062), .0175, 'rubber', root, bevel=.003)
        self.seat_pad(-.30, .15)
        self.tower('m', 0, .66, 180, top + .08)
        self.box('Top beam', (.060, .66 - y0 + .05, .055), (0, (.66 + y0 - .05) / 2, top + .075), 'frame', bevel=.008)
        knee = self.head('calf_l')
        for sx in (-1, 1):                                          # they hold the knees, so the hips cannot turn along
            self.box(f'Knee pad {sx}', (.055, .160, .120), (sx * (abs(knee.x) + .088), knee.y + .035, knee.z - .010), 'pad', bevel=.022)
            self.box(f'Knee post {sx}', (.040, .045, knee.z - .05), (sx * (abs(knee.x) + .128), knee.y + .035, (knee.z - .05) / 2 + .02), 'frame', bevel=.008)
        self.base(knee.y - .02, .66, (knee.y + .035, 2 * abs(knee.x) + .30, True))

    def pose_torsomachine(self, p):
        way = 1 - 2 * p
        self._twist_seat(way)
        m = Matrix.Translation((0, self.twist_y, 0)) @ Matrix.Rotation(rad(sum(self.MACHINE_TWIST) * way), 4, 'Z')
        self.moving['yoke'].matrix_world = m
        r, g = m.to_3x3(), self.twist_grip
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, m @ Vector((sx * g.x, g.y - self.twist_y, g.z)), Z, r @ Vector((0, -1, .05)), r @ Vector((sx * .75, .55, -.80)), .5)
        self.lift('m', .26 * p)
