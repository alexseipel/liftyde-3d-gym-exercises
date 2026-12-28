# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with an elastic band: stretched between two points like a cable, but without a tower."""
import math

import numpy as np
from mathutils import Vector

from scene import UP_FIRST, X, Y, Z, across, rad, soft, swing

EXERCISES = {
    'bandfly': dict(id='band-fly', name='Fly', equipment='Resistance band', working=['chest'], helping=['front delts'],
        beats=UP_FIRST, az=40, el=9, at=(0, .24, .96), dist=12.6, lens=92),
    'bandlateral': dict(id='band-lateral-raise', name='Lateral raise', equipment='Resistance band', working=['side delts'], helping=[],
        beats=UP_FIRST, az=26, el=7, at=(0, -.05, .92), dist=9.4, lens=92),
    'bandfacepull': dict(id='band-face-pull', name='Face pull', equipment='Resistance band', working=['rear delts'], helping=['upper back', 'side delts'],
        beats=UP_FIRST, az=128, el=9, at=(0, -.55, .96), dist=11.0, lens=92),
    'pullapart': dict(id='band-pull-apart', name='Pull-apart', equipment='Resistance band', working=['rear delts', 'upper back'], helping=[],
        beats=UP_FIRST, az=146, el=9, at=(0, -.1, .94), dist=9.8, lens=92),
    'bandrow': dict(id='band-seated-row', name='Seated row', equipment='Resistance band', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=122, el=14, at=(0, -.34, .46), dist=8.8, lens=92),
    'bandpulldown': dict(id='band-lat-pulldown', name='Lat pulldown', equipment='Resistance band', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=146, el=8, at=(0, .1, 1.16), dist=11.8, lens=92),
    'bandpullup': dict(id='band-assisted-pull-up', name='Assisted pull-up', equipment='Resistance band', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=140, el=6, at=(0, .05, 1.4), dist=12.8, lens=92),
    'bandcurl': dict(id='band-curl', name='Biceps curl', equipment='Resistance band', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=36, el=7, at=(0, -.05, .92), dist=9.0, lens=92),
    'bandpushdown': dict(id='band-triceps-pushdown', name='Triceps pushdown', equipment='Resistance band', working=['triceps'], helping=[],
        beats=UP_FIRST, az=106, el=7, at=(0, -.28, 1.14), dist=11.8, lens=92),
    'bandwalk': dict(id='band-lateral-walk', name='Lateral walk', equipment='Resistance band', working=['outer hips', 'glutes'], helping=[],
        beats=[(2.4, 1), (.3, 1), (2.4, 0), (.3, 0)], az=148, el=8, at=(0, .02, .86), dist=9.4, lens=92),
}


class Bands:
    # --- used by several of the following --------------------------------------------------------------

    def _band(self, name, flat=False):
        """A piece of band that is stretched between two points in every pose: a tube, or a flat strip on its edge."""
        if not flat:
            return self.thread(name, .0085, 'rubber')
        o = self.box(name, (.005, .055, 1), (0, 0, .5), 'rubber', bevel=0)
        self.cables.append(o)
        return o

    def _post(self, x, y, high, top=None):
        """A post with the band tied round it. Returns where the band leaves it."""
        top = top or high + .16
        self.box(f'Post {x}', (.08, .08, top), (x, y, top / 2), 'frame', bevel=.010)
        self.box(f'Post foot {x}', (.50, .50, .035), (x, y, .0175), 'frame', bevel=.012)
        self.box(f'Loop {x}', (.098, .098, .030), (x, y, high), 'rubber', bevel=.008)
        return Vector((x, y - math.copysign(.052, y), high))

    def _band_grips(self):
        """A handle for each hand with its band."""
        self.bands = {}
        for s in 'lr':
            self.handle(s)
            self.bands[s] = self._band('Band ' + s)

    def _pull_band(self, s, at, axis, anchor, beside=Vector()):
        """`beside`: how far the forearm pushes the end of the handle out of the straight line."""
        m = across(axis, (Vector(anchor) - at).normalized() * .15 + beside).to_4x4()
        m.translation = at
        self.moving['grip_' + s].matrix_world = m
        self.stretch(self.bands[s], at + m.to_3x3() @ Z * .150, anchor)

    def _band_ends(self):
        """The bare ends of a band, one in each fist."""
        self.bands = {}
        for s in 'lr':
            self.rod('Band end ' + s, (-.075, 0, 0), (.058, 0, 0), .0110, 'rubber', self.empty('grip_' + s), seg=14, bevel=.003)
            self.bands[s] = self._band('Band ' + s)

    def _pull_end(self, s, at, way, anchor):
        """The band leaves the fist in the direction `way`."""
        way = Vector(way).normalized()
        m = way.to_track_quat('X', 'Z').to_matrix().to_4x4()
        m.translation = at
        self.moving['grip_' + s].matrix_world = m
        self.stretch(self.bands[s], at + way * .055, anchor)

    def _under_feet(self, half, y):
        """The band runs under both shoes and comes up on the outside. Returns where, for each side."""
        self.stretch(self._band('Band under the feet'), (-half, y, .0085), (half, y, .0085))
        return {s: Vector((sx * half, y, .0085)) for s, sx in (('l', 1), ('r', -1))}

    # --- fly -------------------------------------------------------------------------------------------

    def build_bandfly(self):
        self.ties = {s: self._post(sx * 1.15, .65, 1.34) for s, sx in (('l', 1), ('r', -1))}
        self._band_grips()
        self.pose_bandfly(0)

    def pose_bandfly(self, p):
        self.split_stance(-.24, .30, 7, .892)
        self.turn('head', X, -5)
        self.shrug(back=9 - 14 * p, lean=7)
        for s, sx in (('l', 1), ('r', -1)):
            open_, bend = rad(88 - 87 * p), rad(24)                 # the elbow keeps its angle, only the shoulder moves
            flat = lambda a, z: Vector((sx * math.sin(a), -math.cos(a), z)).normalized()
            d, e = flat(open_, -.20 + .03 * p), flat(open_ - bend, -.10 + .06 * p)
            axis = Vector((0, -.25 * (1 - p), 1))
            at = self.arm(s, d, e, axis, False)
            self._pull_band(s, at, (axis - e * axis.dot(e)).normalized(), self.ties[s], X * (sx * .040 * p))

    # --- lateral raise ---------------------------------------------------------------------------------

    def build_bandlateral(self):
        self._band_grips()
        self.ties = self._under_feet(.190, -.055)
        self.pose_bandlateral(0)

    def pose_bandlateral(self, p):
        self._stand(3)
        self.turn('head', X, -3)
        self.shrug(up=17 * soft(p * 1.1 - .1))
        a, plane, bend = rad(16 + 72 * p), rad(16), rad(14)
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a) * math.cos(plane), -math.sin(a) * math.sin(plane), -math.cos(a)))
            fwd = (-Y + d * d.y).normalized()
            e = d * math.cos(bend) + fwd * math.sin(bend)
            at = self.arm(s, d, e, -Y, False)
            self._pull_band(s, at, (-Y + e * e.y).normalized(), self.ties[s])

    # --- face pull -------------------------------------------------------------------------------------

    def build_bandfacepull(self):
        self.tie = self._post(0, -1.42, 1.56)
        self._band_ends()
        self.pose_bandfacepull(0)

    def pose_bandfacepull(self, p):
        self._stand(-1)
        self.shrug(back=-8 + 24 * soft(p), up=3)
        for s, sx in (('l', 1), ('r', -1)):
            d = swing((-sx * .04, -1, .02), (sx * .96, .16, .02), p)
            e = swing((-sx * .24, -1, .08), (-sx * .58, -.36, .80), soft(p))
            axis = swing((0, .35, .94), (0, .96, .28), p)
            at = self.arm(s, d, e, axis, False)
            self._pull_end(s, at, -(axis - e * axis.dot(e)), self.tie + X * sx * .030)

    # --- pull-apart ------------------------------------------------------------------------------------

    def build_pullapart(self):
        co = self.torso()
        z = self.rig.data.bones['upperarm_l'].head_local.z
        self.chest = float(co[(abs(co[:, 0]) < .12) & (abs(co[:, 2] - z + .06) < .05), 1].min()) - .012
        self._band_ends()
        self._stand(0)
        self.shrug(back=18)
        sh = self.head('upperarm_l')
        far = self.pb('upperarm_l').bone.length + self.pb('lowerarm_l').bone.length + .10
        self.wide = 90 - math.degrees(math.asin((sh.y - self.chest) / far)) + 4
        self.pose_pullapart(0)

    def pose_pullapart(self, p):
        self._stand(0)
        self.shrug(back=-9 + 27 * soft(p), up=-1)
        ends = {}
        for s, sx in (('l', 1), ('r', -1)):
            a, bend = rad(-1 + (self.wide + 1) * p), rad(9)
            flat = lambda q: Vector((sx * math.sin(q), -math.cos(q), -.05))
            d, e = flat(a + bend / 2), flat(a - bend / 2)
            thumb = Vector((-sx * math.cos(a), -math.sin(a), 0))
            at = self.arm(s, d, e, thumb, False)
            thumb = (thumb - e * thumb.dot(e) / e.length_squared).normalized()
            ends[s] = (at, thumb)
        mouth = {s: at + way * .055 for s, (at, way) in ends.items()}
        for s, (at, way) in ends.items():
            self._pull_end(s, at, way, (mouth['l'] + mouth['r']) / 2)

    # --- seated row ------------------------------------------------------------------------------------

    def _floor_seat(self, p):
        self.reset()
        lean = 5 - 7 * p
        self.trunk((0, 0, self.seat_high), lean)
        self.turn('head', X, -.6 * lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * .10, -.885, .062 + .014)), Vector((sx * .10, -.1, 1)), -84)
        self.shrug(back=-11 + 27 * soft(p), up=2 - 5 * p, lean=lean)

    def build_bandrow(self):
        self.exercise_mat(-1.18, .42)
        self.seat_high = .30
        self._floor_seat(0)
        self.seat_high -= self._lowest(('pelvis', .24)) + .010
        self._floor_seat(0)
        self._band_grips()
        sole = self.head('foot_l')
        self.ties = {s: Vector((sx * .165, sole.y - .085, sole.z + .085)) for s, sx in (('l', 1), ('r', -1))}
        self.stretch(self._band('Band round the soles'), self.ties['r'], self.ties['l'])
        self._floor_seat(1)
        co = self.torso()
        belly = (abs(co[:, 0]) < .08) & (abs(co[:, 2] - self.seat_high - .24) < .04) & (co[:, 1] > -.28)
        self.row_end = float(co[belly, 1].min())
        self.pose_bandrow(0)

    def pose_bandrow(self, p):
        self._floor_seat(p)
        sh = self.head('upperarm_l')
        far = self.reach('l', .985)
        low = Vector((.185, 0, self.seat_high + .245))
        low.y = sh.y - math.sqrt(far * far - (sh.z - low.z) ** 2 - (sh.x - low.x) ** 2)
        end = Vector((.215, self.row_end + .030, self.seat_high + .225))
        for s, sx in (('l', 1), ('r', -1)):
            at = low.lerp(end, p)
            at.x *= sx
            to = (self.ties[s] - at).normalized()
            axis = (Z - to * to.z).normalized()                     # thumbs up
            self.hold(s, at, axis, -Y, Vector((sx * (.35 - .15 * p), .25 + .55 * p, -1 + .55 * p)), .85)
            self._pull_band(s, at, axis, self.ties[s])

    # --- lat pulldown ----------------------------------------------------------------------------------

    def _kneel(self, y, lean):
        """Upright on both knees, hips straight."""
        self.reset()
        b = self.rig.data.bones
        knee = Vector((.13, y - .03, .045 + .056))
        back = rad(4)
        self.trunk(Vector((0, knee.y + b['thigh_l'].length * math.sin(back), knee.z + b['thigh_l'].length * math.cos(back) - .004)), lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * knee.x, knee.y + b['calf_l'].length * .994, .054)), Vector((0, -1, -.8)), 168)

    def build_bandpulldown(self):
        self.PULL_CROSS = -.48                                      # behind, the shins need the place
        self.build_pullup()
        self.exercise_mat(-.30, .92)
        self._band_grips()
        self.ties = {s: Vector((sx * .27, 0, self.BAR_HIGH - .020)) for s, sx in (('l', 1), ('r', -1))}
        for s, sx in (('l', 1), ('r', -1)):
            self.rod('Loop ' + s, (sx * .27 - .016, 0, self.BAR_HIGH), (sx * .27 + .016, 0, self.BAR_HIGH), .0235, 'rubber', bevel=.004)
        self.pose_bandpulldown(0)

    def pose_bandpulldown(self, p):
        lean = 1 - 6 * p
        self._kneel(.14, lean)
        self.turn('head', X, -5 + 3 * p)
        self.shrug(up=22 * (1 - p) ** 1.2 - 5 * p, back=12 * p, lean=lean)
        sh = self.head('upperarm_l')
        high = Vector((.285, sh.y - .10, 0))
        high.z = sh.z + math.sqrt(self.reach('l', .985) ** 2 - (high.x - sh.x) ** 2 - (high.y - sh.y) ** 2)
        low = Vector((.300, sh.y - .170, sh.z + .010))
        for s, sx in (('l', 1), ('r', -1)):
            at = high.lerp(low, p)
            at.x *= sx
            self.hold(s, at, Vector((-sx, -.12, 0)), Vector((0, -.06, 1)), Vector((sx * (.80 - .20 * p), -.30 + .30 * p, -.55 - .35 * p)), .8)
            self._pull_band(s, at, Vector((-sx, -.12, 0)).normalized(), self.ties[s])

    # --- assisted pull-up ------------------------------------------------------------------------------

    def build_bandpullup(self):
        self.build_pullup()
        self.loop = {n: self._band('Band ' + n) for n in ('in', 'out', 'under')}
        self.rod('Loop', (.085 - .045, 0, self.BAR_HIGH), (.085 + .045, 0, self.BAR_HIGH), .0235, 'rubber', bevel=.004)
        self.pose_bandpullup(0)

    def pose_bandpullup(self, p):
        self._pull_body(p)
        z = self.BAR_HIGH
        b = self.rig.data.bones
        hip = self.head('thigh_l')
        a = rad(67)
        knee = hip + Vector((.0, -math.sin(a), -math.cos(a))) * b['thigh_l'].length
        low = rad(24)
        ankle = knee + Vector((0, math.sin(low), -math.cos(low))) * b['calf_l'].length * .999
        self.leg('l', ankle, Vector((0, -1, .3)), 46)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.80 - .15 * p), -.30 + .30 * p, -.55 - .35 * p))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, z)), X * -sx, Vector((-sx * .02, -.06, 1)), pole, .8)
        knee = self.head('calf_l')
        shin, up = ((self.pb(n).tail - self.pb(n).head).normalized() for n in ('calf_l', 'thigh_l'))
        under = knee + (shin - up).normalized() * .118              # in the hollow between thigh and calf
        for n, dx in (('in', -.110), ('out', .110)):
            self.stretch(self.loop[n], under + X * dx, Vector((.085 + math.copysign(.026, dx), 0, z - .018)))
        self.stretch(self.loop['under'], under - X * .110, under + X * .110)

    # --- biceps curl -----------------------------------------------------------------------------------

    def build_bandcurl(self):
        self._band_grips()
        self.ties = self._under_feet(.190, -.055)
        self.pose_bandcurl(0)

    def pose_bandcurl(self, p):
        self._stand(1)
        self.shrug(back=5)
        flex = rad(18 + 118 * p)
        for s, sx in (('l', 1), ('r', -1)):
            e = Vector((sx * (.22 - .12 * p), -math.sin(flex), -math.cos(flex)))
            axis = Vector((sx, .10 * (1 - p), 0))
            at = self.arm(s, Vector((sx * .13, -.10, -1)), e, axis, False)
            self._pull_band(s, at, (axis - e * axis.dot(e) / e.length_squared).normalized(), self.ties[s])

    # --- triceps pushdown ------------------------------------------------------------------------------

    def build_bandpushdown(self):
        self.tie = self._post(0, -.88, 2.06)
        self._band_ends()
        self.pose_bandpushdown(0)

    def pose_bandpushdown(self, p):
        self._stand(11)
        self.turn('neck_01', X, -3)
        self.shrug(back=5, lean=11)
        for s, sx in (('l', 1), ('r', -1)):
            flex = rad(100 - 93 * p)
            e = Vector((sx * (-.26 + .36 * p), -math.sin(flex), -math.cos(flex)))
            at = self.arm(s, Vector((sx * .10, -.06, -1)), e, self._index_side(e), False)
            self._pull_end(s, at, self._index_side(e), self.tie + X * sx * .030)

    # --- lateral walk ----------------------------------------------------------------------------------

    SIDE_STEP, NARROW = .27, .115

    def build_bandwalk(self):
        self.ring = {}
        for s in 'lr':
            root = self.empty('ring_' + s)
            self.rod('Ring ' + s, (0, 0, -.0275), (0, 0, .0275), self._thigh_at(s)[1], 'rubber', root, bevel=.003)
            self.ring[s] = root
        self.strips = [self._band('Band front', True), self._band('Band back', True)]
        self._walk_body(0)
        self.pose_bandwalk(0)

    def _walk_body(self, p):
        """One foot steps out against the band, then the other follows. Played back, it is the walk the other way."""
        first, then = soft(min(p * 2, 1)), soft(max(p * 2 - 1, 0))
        x0 = -self.SIDE_STEP / 2
        foot = {'l': x0 + self.NARROW + self.SIDE_STEP * first, 'r': x0 - self.NARROW + self.SIDE_STEP * then}
        up = {'l': .050 * math.sin(math.pi * first) ** 1.2, 'r': .040 * math.sin(math.pi * then) ** 1.2}
        self.reset()
        mid = (foot['l'] + foot['r']) / 2
        z0 = self.rig.data.bones['foot_l'].head_local.z
        self.trunk((mid, .150, .800), 20)
        self.turn('neck_01', X, -5)
        self.turn('head', X, -8)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((foot[s], 0, z0 + up[s])), Vector((sx * .14, -1, 0)), 0, 6)

    def pose_bandwalk(self, p):
        self._walk_body(p)
        self._hands_on_hips()
        mid = {}
        for s in 'lr':
            hip, knee = self.head('thigh_' + s), self.head('calf_' + s)
            up = (hip - knee).normalized()
            c = knee + up * .115
            m = up.to_track_quat('Z', 'Y').to_matrix()
            mid[s] = c + m @ self._thigh_at(s)[0]
            q = m.to_4x4()
            q.translation = mid[s]
            self.moving['ring_' + s].matrix_world = q
        r = self._thigh_at('l')[1]
        for o, y in zip(self.strips, (-1, 1)):
            self.stretch(o, mid['r'] + Y * y * (r - .003), mid['l'] + Y * y * (r - .003))

    def _thigh_at(self, s):
        """Middle and radius of the thigh where the band sits, seen along the thigh."""
        if not hasattr(self, 'thighs'):
            self.thighs = {}
        if s not in self.thighs:
            b = self.rig.data.bones
            hip, knee = b['thigh_' + s].head_local, b['calf_' + s].head_local
            up = (hip - knee).normalized()
            m = np.array(up.to_track_quat('Z', 'Y').to_matrix().transposed())
            co = np.array([v.co for v in self.body.data.vertices])
            co = (co - np.array(knee + up * .115)) @ m.T
            q = co[(abs(co[:, 2]) < .022) & (np.hypot(co[:, 0], co[:, 1]) < .13)][:, :2]
            lo, hi = q.min(0), q.max(0)
            self.thighs[s] = (Vector((*((lo + hi) / 2), 0)), float((hi - lo).max()) / 2 + .004)
        return self.thighs[s]
