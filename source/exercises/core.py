# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises for the abs, on the floor or hanging."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, HOLD, MAT, UP_FIRST, X, Y, Z, frame3, positions, rad, soft, update

EXERCISES = {
    'crunch': dict(id='crunch', name='Crunch', equipment='Bodyweight', working=['abs'], helping=[],
        beats=UP_FIRST, az=60, el=15, at=(0, .06, .24), dist=8.0, lens=95),
    'situp': dict(id='sit-up', name='Sit-up', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=50, el=12, at=(0, .06, .4), dist=8.8, lens=92),
    'bicyclecrunch': dict(id='bicycle-crunch', name='Bicycle crunch', equipment='Bodyweight', working=['abs', 'obliques'], helping=[],
        beats=[(1.1, 1), (.25, 1), (1.1, 0), (.25, 0)], az=58, el=15, at=(0, .02, .3), dist=9.0, lens=92),
    'kneeraise': dict(id='hanging-knee-raise', name='Hanging knee raise', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=58, el=5, at=(0, -.16, 1.24), dist=11.4, lens=95),
    'sideplank': dict(id='side-plank', name='Side plank', equipment='Bodyweight', working=['obliques'], helping=['abs', 'outer hips'],
        beats=HOLD, az=22, el=10, at=(0, 0, .3), dist=8.8, lens=95),
    'deadbug': dict(id='dead-bug', name='Dead bug', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=58, el=16, at=(0, .06, .3), dist=8.8, lens=92),
    'mountainclimber': dict(id='mountain-climber', name='Mountain climber', equipment='Bodyweight', working=['abs'], helping=['obliques', 'quads', 'front delts'],
        beats=[(1.9, 1), (0, 1), (1.9, 0), (0, 0)], az=66, el=10, at=(0, -.62, .36), dist=9.8, lens=95, keys=49),
    'russiantwist': dict(id='russian-twist', name='Russian twist', equipment='Weight plate', working=['obliques', 'abs'], helping=[],
        beats=[(1.5, 1), (.3, 1), (1.5, 0), (.3, 0)], az=24, el=15, at=(0, .06, .38), dist=8.6, lens=92),
    'abwheel': dict(id='ab-wheel-rollout', name='Ab wheel rollout', equipment='Ab wheel', working=['abs'], helping=['obliques'],
        beats=DOWN_FIRST, az=62, el=11, at=(0, -.4, .32), dist=10.6, lens=92),
    'lyinglegraise': dict(id='lying-leg-raise', name='Lying leg raise', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=14, at=(0, .02, .36), dist=9.2, lens=92),
    'parallelkneeraise': dict(id='parallel-bar-knee-raise', name='Knee raise on parallel bars', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=56, el=8, at=(0, -.04, 1.04), dist=10.4, lens=95),
    'parallellegraise': dict(id='parallel-bar-leg-raise', name='Leg raise on parallel bars', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=60, el=8, at=(0, -.1, 1.02), dist=11.0, lens=95),
    'reversecrunch': dict(id='reverse-crunch', name='Reverse crunch', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=13, at=(0, .2, .32), dist=8.4, lens=92),
    'declinesitup': dict(id='decline-sit-up', name='Decline sit-up', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=11, at=(0, .1, .66), dist=9.6, lens=92),
    'declinecrunch': dict(id='decline-crunch', name='Decline crunch', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=11, at=(0, .1, .6), dist=9.4, lens=92),
    'platecrunch': dict(id='weighted-crunch', name='Weighted crunch', equipment='Weight plate', working=['abs'], helping=[],
        beats=UP_FIRST, az=66, el=13, at=(0, .1, .3), dist=8.4, lens=92),
    'copenhagen': dict(id='copenhagen-plank', name='Copenhagen plank', equipment='Bodyweight', working=['inner thighs'], helping=['obliques', 'abs'],
        beats=HOLD, az=20, el=11, at=(.24, 0, .36), dist=10.0, lens=95),
    'vup': dict(id='v-up', name='V-up', equipment='Bodyweight', working=['abs'], helping=['obliques', 'quads'],
        beats=[(1.35, 1), (.28, 1), (1.75, 0), (.42, 0)], az=66, el=12, at=(0, .16, .42), dist=11.0, lens=92),
    'obliquecrunch': dict(id='oblique-crunch', name='Oblique crunch', equipment='Bodyweight', working=['obliques'], helping=['abs'],
        beats=UP_FIRST, az=40, el=20, at=(.06, .12, .22), dist=8.6, lens=92),
    'bodytwist': dict(id='bodyweight-russian-twist', name='Russian twist', equipment='Bodyweight', working=['obliques', 'abs'], helping=[],
        beats=[(1.4, 1), (.3, 1), (1.4, 0), (.3, 0)], az=26, el=14, at=(0, .06, .38), dist=8.6, lens=92),
    'toestobar': dict(id='toes-to-bar', name='Toes to bar', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=62, el=4, at=(0, -.1, 1.18), dist=13.0, lens=95),
    'flutterkicks': dict(id='flutter-kicks', name='Flutter kicks', equipment='Bodyweight', working=['abs'], helping=['obliques', 'quads'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=66, el=14, at=(0, .02, .2), dist=9.6, lens=92, keys=49),
    'lsit': dict(id='l-sit', name='L-sit', equipment='Bodyweight', working=['abs'], helping=['quads', 'triceps'],
        beats=HOLD, az=62, el=10, at=(0, -.22, .62), dist=9.4, lens=92),
    'birddog': dict(id='bird-dog', name='Bird dog', equipment='Bodyweight', working=['abs', 'lower back'], helping=['glutes', 'hamstrings', 'rear delts'],
        beats=[(1.3, 1), (.9, 1), (1.4, 0), (.4, 0)], az=74, el=12, at=(0, -.1, .42), dist=10.4, lens=95),
    'hollowhold': dict(id='hollow-hold', name='Hollow hold', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=HOLD, az=70, el=13, at=(0, .15, .26), dist=10.8, lens=92),
    'dragonflag': dict(id='dragon-flag', name='Dragon flag', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=DOWN_FIRST, az=72, el=9, at=(0, -.06, .9), dist=12.4, lens=92),
}


class Core:
    # --- used by several of the following --------------------------------------------------------------

    def _leg_out(self, s, thigh, shin, half, point=18):
        """A leg in the air: thigh and shin `thigh` and `shin` degrees above level, pointing away from the head."""
        sx, b, hip = 1 if s == 'l' else -1, self.rig.data.bones, self.head(f'thigh_{s}')
        way = lambda a: Vector((0, -math.cos(rad(a)), math.sin(rad(a))))
        ankle = hip + way(thigh) * b['thigh_l'].length + way(shin) * b['calf_l'].length
        ankle.x = sx * half
        self.leg(s, ankle, way(thigh + 90) * 1.0 + X * sx * .05, -(90 + shin) + point, 4)

    def _hands_behind_head(self, sides='lr'):
        """Fingertips behind the ears, elbows wide."""
        if not hasattr(self, 'skull'):
            co = np.array([v.co for v in self.body.data.vertices])
            self.skull = float(co[(abs(co[:, 0]) < .05) & (abs(co[:, 2] - 1.655) < .03), 1].max())
        head = self.on_chest('head')
        r = head.to_3x3()
        for s in sides:
            sx = 1 if s == 'l' else -1
            self.cup(s, head @ Vector((sx * .062, self.skull + .004, 1.655)), r @ -Y, r @ Vector((-sx, .06, .16)), r @ Vector((sx * 1, -.30, .55)), self.loose,
                     (.0316, .0103, -sx * .0173, -sx * 16.1, 7.4, -sx * 4.6, .46))

    # --- crunch ----------------------------------------------------------------------------------------

    def build_crunch(self):
        self._lie_down()
        self.nod = self._rest_head(self.flat, gap=.074)             # the hands lie between the head and the mat
        self.exercise_mat(-.82, 1.02)

    def pose_crunch(self, p):
        self._floor_body(self.flat, (4 * p, 13 * p, 14 * p), self.nod + 6 * p)     # ribs to hips, the low back stays down
        self._feet_flat(.140, -.45)
        self._hands_behind_head()

    # --- sit-up ----------------------------------------------------------------------------------------

    SIT, SIT_NOD = -40, 20          # lean of the pelvis at the top, and how far the head comes forward with it

    def _sit_curl(self, p, nod=0.0):
        """How round the back is on the way up, bone by bone, and how far the chin is down: head and shoulders come first."""
        roll = math.sin(math.pi * min(p * 1.05, 1) ** .72)
        curl = 13 * p + 14 * roll
        return (curl * .8, curl, curl * .9), nod + 14 * roll + self.SIT_NOD * p

    def _sit(self, p):
        self._floor_body(self.flat + (self.SIT - self.flat) * soft(p) ** 1.15, *self._sit_curl(p, self.nod))
        self._feet_flat(.140, -.62)

    def build_situp(self):
        self._lie_down()
        self.exercise_mat(-.94, 1.02)
        self.sit_high = {}
        rest = self.floor_hip.z
        for i in range(7):                                          # the hips roll on the mat: how high they are along the way
            for _ in range(2):
                self._sit(i / 6)
                self.floor_hip.z += .001 - self._lowest(('pelvis', .17))
            self.sit_high[i] = self.floor_hip.z
        self.sit_high[0] = rest
        foot = self.head('foot_l')
        y, z = foot.y - .055, foot.z + .055
        self.rod('Foot roller', (-.27, y, z), (.27, y, z), .040, 'pad', bevel=.014)        # it holds the feet down
        for sx in (-1, 1):
            self.box(f'Roller post {sx}', (.035, .040, z + .012), (sx * .290, y, (z + .012) / 2), 'frame', bevel=.006)
            self.box(f'Roller foot {sx}', (.050, .30, .030), (sx * .290, y, .015), 'frame', bevel=.006)

    def pose_situp(self, p):
        i = min(int(p * 6), 5)
        self.floor_hip.z = self.sit_high[i] + (self.sit_high[i + 1] - self.sit_high[i]) * (p * 6 - i)
        self._sit(p)
        self._hands_on_ribs()

    # --- bicycle crunch --------------------------------------------------------------------------------

    def _long_axis(self):
        """The way the trunk points, from the hips to the neck."""
        return (self.pb('spine_03').tail - self.pb('spine_01').head).normalized()

    def build_bicyclecrunch(self):
        self._lie_down()
        self.nod = self._rest_head(self.flat, gap=.064)
        self.exercise_mat(-1.02, 1.02)

    def pose_bicyclecrunch(self, p):
        """One elbow and the other knee come together, then the other two. The shoulder blades stay up."""
        way = 1 - 2 * p
        self._floor_body(self.flat, (4, 13, 14), self.nod + 8)
        self.pb('pelvis').location += self.pb('pelvis').bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, .012))
        update()
        axis = self._long_axis()
        for n, a in (('spine_01', 7), ('spine_02', 10), ('spine_03', 11)):
            self.turn(n, axis, a * way)
        for s, out in (('l', p), ('r', 1 - p)):
            self._leg_out(s, 116 - 97 * out, 2 + 11 * out, .095, 26)
        self._hands_behind_head()

    # --- hanging knee raise ----------------------------------------------------------------------------

    def build_kneeraise(self):
        self.build_legraise()
        self.HANG_LEGS = lambda p: (3 + 129 * p, -7 - 9 * math.sin(math.pi * min(1, p * 1.2)) + 22 * p * p)

    def pose_kneeraise(self, p):
        self.pose_legraise(p)

    # --- side plank ------------------------------------------------------------------------------------

    def _on_side(self, tip):
        """The straight body on its left side, `tip` degrees from standing, feet on top of each other."""
        self.reset()
        r = Matrix.Rotation(rad(tip), 3, 'Y')
        rest = self.rig.data.bones['foot_l'].head_local
        base = Vector((-.62, 0, self.side_foot))                    # the ankle of the lower leg
        place = lambda q: base + r @ (Vector(q) - Vector((.050, rest.y, rest.z)))
        p = self.pb('pelvis')
        p.matrix = Matrix.Translation(place(self.hip0)) @ r.to_4x4() @ Matrix.Translation(-self.hip0) @ p.bone.matrix_local
        update()
        for s, x, y in (('l', .050, 0), ('r', -.048, .012)):
            self.limb(f'thigh_{s}', f'calf_{s}', place((x, rest.y + y, rest.z)), r @ Vector((0, -1, 0)))
            f = self.pb(f'foot_{s}')
            m = (r @ f.bone.matrix_local.to_3x3()).to_4x4()
            m.translation = f.head
            f.matrix = m
            self.pb(f'ball_{s}').matrix_basis.identity()
        update()
        return r

    def _side_tip(self, height):
        """The tip that brings the lower shoulder to this height."""
        lo, hi = 50.0, 88.0
        for _ in range(16):
            mid = (lo + hi) / 2
            self._on_side(mid)
            lo, hi = (mid, hi) if self.head('upperarm_l').z > height else (lo, mid)
        return mid

    def build_sideplank(self):
        self.box('Mat', (1.95, .72, MAT), (.10, -.06, MAT / 2), 'frame', bevel=.004)
        self.side_foot = .1
        for _ in range(3):                                          # the edge of the lower shoe is on the mat
            self._on_side(72)
            low = min(float(positions(o)[:, 2].min()) for o in self.shoes)
            self.side_foot += MAT + .001 - low
        b = self.rig.data.bones
        self.side_elbow = .046 + MAT
        self.side_tip = self._side_tip(self.side_elbow + b['upperarm_l'].length * .992)
        self._on_side(self.side_tip)
        sh = self.head('upperarm_l')
        self.side_at = Vector((sh.x, sh.y, self.side_elbow))        # the elbow is right under the shoulder

    def pose_sideplank(self, p):
        self._on_side(self.side_tip - .35 * p)                      # a hold: nothing but the breath moves
        self._on_forearm()
        self._hands_on_hips('r')

    def _on_forearm(self):
        """The left forearm lies on the mat, pointing ahead."""
        elbow = self.side_at
        l = self.pb('lowerarm_l').bone.length
        wrist = elbow + Vector((.10, -1, 0)).normalized() * l
        _, ax, kn = self.grip['l']
        self.fingers('l', self.fist)
        self.limb('upperarm_l', 'lowerarm_l', wrist, Vector((.05, .15, -1)))
        ha = self.pb('hand_l')
        m = (frame3(Z, wrist - elbow) @ frame3(ax, kn).transposed()).to_4x4()
        m.translation = ha.head
        ha.matrix = m
        update()

    # --- dead bug --------------------------------------------------------------------------------------

    def _arm_up(self, s, back):
        """A long arm, `back` degrees from straight up toward the head, the hand open and the palm turned in."""
        sx, b = 1 if s == 'l' else -1, self.rig.data.bones
        d = Vector((sx * .03, math.sin(rad(back)), math.cos(rad(back)))).normalized()
        reach = (b['upperarm_l'].length + b['lowerarm_l'].length) * .990
        palm = Vector((-sx, 0, 0))
        at = self.head(f'upperarm_{s}') + d * (reach + .070) + palm * .022
        self.cup(s, at, palm, d, Vector((sx * 1, .2, -.1)), self.loose)

    def build_deadbug(self):
        self._lie_down()
        self.exercise_mat(-.98, 1.06)

    def pose_deadbug(self, p):
        self._floor_body(self.flat, (0, 0, 0), self.nod)            # the low back stays on the mat
        q = soft(p)
        self._leg_out('l', 90, 0, .105)
        self._leg_out('r', 90 - 87 * p, 1 - 3 * p, .105, 18 + 8 * q)
        self._arm_up('r', 0)
        self._arm_up('l', 80 * p)

    # --- mountain climber ------------------------------------------------------------------------------

    CLIMBS = 2                      # each leg this often in one round

    def build_mountainclimber(self):
        self.build_pushup()

    def pose_mountainclimber(self, p):
        """One knee after the other comes to the chest and goes back. One foot is always on the floor, so hands, shoulders and hips stay."""
        u = (p * self.CLIMBS) % 1.0
        go = [soft(min(v, 1 - v) / .45) if 0 < v < 1 else 0 for v in (2 * u, 2 * u - 1)]
        lean = self.lean_top + 6                                    # the hips a little above the line, so that the knees pass over the mat
        self.reset()
        self.trunk(self.ankle + Matrix.Rotation(rad(self.lean_top), 3, 'X') @ (self.hip0 - self.rest_ankle) + Z * .055, lean)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -8)
        self.shrug(back=-8, lean=lean)
        hip = (self.head('thigh_l') + self.head('thigh_r')) / 2
        near = Vector((0, hip.y - .005, .232))
        for s, sx, k in (('l', 1, go[0]), ('r', -1, go[1])):
            ankle = self.ankle.lerp(near, k) + Vector((sx * (.110 - .015 * k), 0, .085 * math.sin(math.pi * k)))
            self.leg(s, ankle, Vector((sx * .06, -1, -.35 - .4 * (1 - k))), self.TIPTOE - 14 * k, 4)
            self.plant(s, Vector((sx * self.hand.x, self.hand.y, self.hand.z)), Vector((-sx * .10, -1, 0)), Vector((sx * .80, .85, .25)))

    # --- russian twist ---------------------------------------------------------------------------------

    TWIST_LEAN, TWIST, TWIST_ARMS = -45, (9, 13, 14), 20       # the spine turns part by part, the arms go on a little

    def _twist_body(self, way):
        self.reset()
        self.trunk(self.floor_hip, self.TWIST_LEAN)
        for n, a in (('spine_01', 6), ('spine_02', 5), ('neck_01', 12), ('head', 10)):
            self.turn(n, X, a)
        axis = Matrix.Rotation(rad(self.TWIST_LEAN), 3, 'X') @ Z
        for n, a in zip(('spine_01', 'spine_02', 'spine_03'), self.TWIST):
            self.turn(n, axis, a * way)
        for s in 'lr':
            self._leg_out(s, 50, -14, .085, 24)
        return axis

    def build_russiantwist(self):
        self.floor_hip = Vector((0, 0, .1))
        for _ in range(3):
            self._twist_body(0)
            self.floor_hip.z += .001 - self._lowest(('pelvis', .17))
        self.exercise_mat(-.70, .90)
        plate = self.empty('plate')
        self.rubber_disc('Plate', -.016, .016, .118, plate)

    def pose_russiantwist(self, p):
        way = 1 - 2 * p                                             # from one side to the other
        axis = self._twist_body(way)
        chest = self.on_chest()
        r = Matrix.Rotation(rad(self.TWIST_ARMS * way), 3, axis) @ chest.to_3x3()
        c = chest @ Vector((0, 0, 1.24)) + r @ Vector((0, self.chest_front - .165, 0))
        m = (r @ Matrix.Rotation(rad(90), 3, 'Z')).to_4x4()
        m.translation = c
        self.moving['plate'].matrix_world = m
        for s, sx in (('l', 1), ('r', -1)):                         # both hands on the rim
            self.cup(s, c + r @ Vector((sx * .120, .010, -.012)), r @ Vector((-sx, 0, 0)), r @ Vector((0, -1, .30)), r @ Vector((sx * .9, .35, -.75)), self.loose)

    @property
    def chest_front(self):
        """How far in front the chest is on the standing figure, at the height of crossed hands."""
        if not hasattr(self, '_chest_front'):
            co = np.array([v.co for v in self.body.data.vertices])[:]
            self._chest_front = float(co[(abs(abs(co[:, 0]) - .10) < .04) & (abs(co[:, 2] - 1.36) < .03), 1].min())
        return self._chest_front

    # --- ab wheel rollout ------------------------------------------------------------------------------

    WHEEL, WHEEL_GRIP = .095, .092
    ROLL = ((6, 60), (58, 83))      # thighs and trunk from vertical, kneeling over the wheel and rolled out

    def build_abwheel(self):
        self.box('Mat', (.62, .74, MAT), (0, .20, MAT / 2), 'frame', bevel=.004)
        wheel = self.empty('wheel')
        for sx in (-1, 1):
            self.rubber_disc(f'Wheel {sx}', sx * .004, sx * .030, self.WHEEL, wheel, hub=False)
            self.rod(f'Wheel hub {sx}', (sx * .028, 0, 0), (sx * .036, 0, 0), .040, 'accent', wheel, bevel=.003)
            self.rod(f'Wheel grip {sx}', (sx * .036, 0, 0), (sx * .150, 0, 0), .0165, 'rubber', wheel, bevel=.003)
            for i in range(3):                                      # so that one sees it turn
                a = rad(120 * i)
                self.rod(f'Wheel hole {sx}{i}', (sx * .029, .064 * math.cos(a), .064 * math.sin(a)), (sx * .0325, .064 * math.cos(a), .064 * math.sin(a)), .015, 'steel', wheel, seg=16)
        self.wheel_from = None

    def pose_abwheel(self, p):
        """Hips and arms open together, the back stays straight."""
        self.reset()
        b = self.rig.data.bones
        (t0, l0), (t1, l1) = self.ROLL
        thigh, lean = rad(t0 + (t1 - t0) * p), l0 + (l1 - l0) * p
        knee = Vector((.120, 0, MAT + .056))
        hip = Vector((0, -b['thigh_l'].length * math.sin(thigh), knee.z + b['thigh_l'].length * math.cos(thigh) - .004))
        self.trunk(hip, lean)
        for n, a in (('spine_01', 5), ('spine_02', 4), ('spine_03', 2), ('neck_01', -5), ('head', -7)):
            self.turn(n, X, a)
        self.shrug(up=-2 + 14 * p, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * knee.x, knee.y + b['calf_l'].length * .994, MAT + .054)), Vector((0, -1, -.8)), 168)
        sh, r = self.head('upperarm_l'), self.reach('l', .990)
        at = Vector((0, sh.y - math.sqrt(max(r * r - (sh.z - self.WHEEL) ** 2 - (sh.x - self.WHEEL_GRIP) ** 2, 0)), self.WHEEL))
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.WHEEL_GRIP, X * -sx, at - sh, Vector((sx * 1, .35, .25)), .9)
        if self.wheel_from is None:
            self.wheel_from = at.y
        self.moving['wheel'].matrix_world = Matrix.Translation(at) @ Matrix.Rotation((self.wheel_from - at.y) / self.WHEEL, 4, 'X')

    # --- used by several of the following --------------------------------------------------------------

    def _chair_body(self, p):
        """Forearms carry the body, the back stays on the pad, the hips tilt up at the end."""
        q, curl = soft(p), soft((p - .35) / .65)
        lean = -1 - 17 * curl

        def body(hip):
            self.reset()
            self.trunk(hip, lean)
            for n, a in (('spine_01', 9), ('spine_02', 6), ('spine_03', 3)):
                self.turn(n, X, a * curl)
            self.turn('neck_01', X, 5 * q)
            self.turn('head', X, 4 * q)
            self.shrug(up=6)
        self.shoulders_to(Vector((0, 0, 1.70)), body)

    def _chair_arm(self, s, sx):
        return self.arm(s, Vector((sx * .22, .02, -1)), Vector((-sx * .03, -1, .02)), Z, False)

    def build_parallelkneeraise(self):
        self.HANG_LEGS = lambda p: (3 + 112 * p, -7 - 9 * math.sin(math.pi * min(1, p * 1.2)) + 20 * p * p)
        self._chair_body(0)
        at = self._chair_arm('l', 1)
        co, el, wr = self.torso(), self.head('lowerarm_l'), self.head('hand_l')
        back = float(co[(abs(co[:, 0]) < .13) & (abs(co[:, 2] - 1.45) < .22), 1].max())
        self.box('Back pad', (.30, .075, .62), (0, back + .034, 1.42), 'pad', bevel=.026)
        self.box('Back rail', (.60, .05, .07), (0, back + .098, 1.36), 'frame', bevel=.008)
        self.box('Back rail low', (.60, .05, .07), (0, back + .098, 1.18), 'frame', bevel=.008)
        top, y = el.z - .045, back + .10
        for sx in (-1, 1):
            x = sx * el.x
            self.box(f'Upright {sx}', (.06, .08, top + .03), (x, y, (top + .03) / 2), 'frame', bevel=.008)
            self.box(f'Arm rail {sx}', (.05, y - at.y + .02, .05), (x, (y + at.y - .02) / 2, top - .085), 'frame', bevel=.008)
            self.box(f'Arm pad {sx}', (.12, el.y + .075 - wr.y - .03, .060), (x, (el.y + .075 + wr.y + .03) / 2, top - .030), 'pad', bevel=.022)
            self.rod(f'Grip {sx}', (sx * at.x, at.y, at.z - .055), (sx * at.x, at.y, at.z + .062), .0170, 'rubber', bevel=.003)
            self.rod(f'Grip foot {sx}', (sx * at.x, at.y, top - .070), (sx * at.x, at.y, at.z - .050), .0130, 'steel')
            self.box(f'Foot {sx}', (.07, 1.05, .05), (x, y - .32, .025), 'frame', bevel=.01)
        self.box('Cross floor', (2 * el.x, .07, .05), (0, y + .12, .026), 'frame', bevel=.01)
        self.box('Cross low', (2 * el.x, .05, .05), (0, y, .46), 'frame', bevel=.01)

    def pose_parallelkneeraise(self, p):
        self._chair_body(p)
        b = self.rig.data.bones
        thigh, shin = (rad(a) for a in self.HANG_LEGS(p))
        way = lambda a: Vector((0, -math.sin(a), -math.cos(a)))
        for s, sx in (('l', 1), ('r', -1)):
            ankle = self.head(f'thigh_{s}') + way(thigh) * b['thigh_l'].length + way(shin) * b['calf_l'].length
            ankle.x = sx * .075
            self.leg(s, ankle, Vector((sx * .03, -math.cos(thigh), math.sin(thigh))), 28 - math.degrees(shin), 3)
            self._chair_arm(s, sx)

    # --- lying leg raise -------------------------------------------------------------------------------

    def build_lyinglegraise(self):
        self._lie_down()
        self.exercise_mat(-.98, 1.06)

    def pose_lyinglegraise(self, p):
        self._floor_body(self.flat, (0, 0, 0), self.nod)
        up = 3 + 85 * p
        for s in 'lr':
            self._leg_out(s, up + 2, up - 4, .070, 24)
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .290, sh.y - .520, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- leg raise on parallel bars --------------------------------------------------------------------

    def build_parallellegraise(self):
        self.build_parallelkneeraise()
        self.HANG_LEGS = lambda p: (3 + 89 * p, -4 + 90 * p)

    def pose_parallellegraise(self, p):
        self.pose_parallelkneeraise(p)

    # --- reverse crunch --------------------------------------------------------------------------------

    ROLL_UP = 46                    # degrees the pelvis rolls up from the mat

    def build_reversecrunch(self):
        self._lie_down()
        self.exercise_mat(-.72, 1.06)
        self._floor_body(self.flat, (0, 0, 0), self.nod)
        self.stay_down = self.head('upperarm_l')

    def pose_reversecrunch(self, p):
        """The back leaves the mat bone by bone from below, the shoulders stay."""
        a = self.ROLL_UP * p

        def body(hip):
            self.floor_hip = hip
            self._floor_body(self.flat - a, (.42 * a, .36 * a, .22 * a), self.nod)
        self.shoulders_to(self.stay_down, body)
        for s, sx in (('l', 1), ('r', -1)):
            self._leg_out(s, 88 + .92 * a, 88 + .92 * a - 90, .075, 24)
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .290, sh.y - .520, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- decline sit-up --------------------------------------------------------------------------------

    SLOPE_TOP = -24                 # lean of the pelvis at the top: the shoulders are over it

    def _slope_sit(self, p):
        flat = -(90 + self.DECLINE) - 1.3
        self._floor_body(flat + (self.SLOPE_TOP - flat) * soft(p) ** 1.15, *self._sit_curl(p))
        for s, sx in (('l', 1), ('r', -1)):                         # locked behind the rollers
            self.leg(s, Vector((sx * self.locked.x, *self.locked.yz)), Vector((0, -.4, 1)), -16, 6)

    def build_declinesitup(self):
        self._decline_bench()
        self._decline_body()
        self.locked = self.head('foot_l')
        self.floor_hip = Vector((0, 0, .640))
        n = Vector((0, math.sin(rad(self.DECLINE)), math.cos(rad(self.DECLINE))))

        def seat():
            """How deep the seat reaches into the bench."""
            co, b = positions(self.body), self.pb('pelvis')
            return float((co[np.linalg.norm(co - np.array((b.head + b.tail) / 2), axis=1) < .23] @ np.array(n)).min())
        self._slope_sit(0)
        rest, self.slope_hips = seat(), [self.floor_hip.copy()]
        for i in range(1, 7):                                       # the hips roll on the pad: where they are along the way
            for _ in range(2):
                self._slope_sit(i / 6)
                self.floor_hip += n * (rest - seat())
            self.slope_hips.append(self.floor_hip.copy())

    def pose_declinesitup(self, p):
        i = min(int(p * 6), 5)
        self.floor_hip = self.slope_hips[i].lerp(self.slope_hips[i + 1], p * 6 - i)
        self._slope_sit(p)
        self._hands_on_ribs()

    # --- decline crunch --------------------------------------------------------------------------------

    def build_declinecrunch(self):
        self._decline_bench()
        self._decline_body()
        self.locked = self.head('foot_l')
        self.floor_hip = Vector((0, 0, .640))

    def pose_declinecrunch(self, p):
        """Only the shoulder blades leave the bench."""
        self._floor_body(-(90 + self.DECLINE) - 1.3, (5 * p, 15 * p, 16 * p), 8 * p)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * self.locked.x, *self.locked.yz)), Vector((0, -.4, 1)), -16, 6)
        self._hands_on_ribs()

    # --- weighted crunch -------------------------------------------------------------------------------

    def build_platecrunch(self):
        self._lie_down()
        self.exercise_mat(-.82, 1.02)
        self._chest_plate(1.325, .126)

    def pose_platecrunch(self, p):
        self._floor_body(self.flat, (4 * p, 13 * p, 14 * p), self.nod + 6 * p)     # ribs to hips, the low back stays down
        self._feet_flat(.140, -.45)
        self._plate_on_chest()
        self._hands_on_plate()

    # --- copenhagen plank ------------------------------------------------------------------------------

    def _hung_by_one(self, tip):
        """The straight body on its left side, `tip` degrees from standing, the right leg on the bench and the left one below it."""
        self.reset()
        b = self.rig.data.bones
        r = Matrix.Rotation(rad(tip), 3, 'Y')
        rest = b['foot_r'].head_local
        base = Vector((-.62, 0, self.rest_top + .040))              # the ankle of the leg on the bench
        place = lambda q: base + r @ (Vector(q) - Vector((-.060, rest.y, rest.z)))
        p = self.pb('pelvis')
        p.matrix = Matrix.Translation(place(self.hip0)) @ r.to_4x4() @ Matrix.Translation(-self.hip0) @ p.bone.matrix_local
        update()
        under = self.rest_top - .075 - .060                         # the other one presses against the bench from below
        low = place((.050, rest.y - .010, rest.z))
        for s, ankle in (('r', base), ('l', Vector((low.x, low.y, min(low.z, under))))):
            self.limb(f'thigh_{s}', f'calf_{s}', ankle, r @ Vector((0, -1, 0)))
            f = self.pb(f'foot_{s}')
            m = (r @ f.bone.matrix_local.to_3x3()).to_4x4()
            m.translation = f.head
            f.matrix = m
            self.pb(f'ball_{s}').matrix_basis.identity()
        update()
        return r

    def build_copenhagen(self):
        self.rest_top, b = .400, self.rig.data.bones
        elbow = .046 + MAT
        lo, hi = 60.0, 120.0
        for _ in range(16):
            mid = (lo + hi) / 2
            self._hung_by_one(mid)
            lo, hi = (mid, hi) if self.head('upperarm_l').z > elbow + b['upperarm_l'].length * .992 else (lo, mid)
        self.side_tip = mid
        self._hung_by_one(mid)
        sh = self.head('upperarm_l')
        self.side_at = Vector((sh.x, sh.y, elbow))
        self.box('Mat', (1.10, .72, MAT), (sh.x - .22, -.06, MAT / 2), 'frame', bevel=.004)
        top, x = self.rest_top - .012, -.60                         # the leg sinks into the pad a little
        self.box('Bench pad', (.29, 1.06, .065), (x, .02, top - .0325), 'pad', bevel=.024)
        self.box('Rail', (.06, .92, .03), (x, .02, top - .078), 'frame', bevel=.008)
        for i, y in enumerate((-.38, .42)):
            self.box(f'Post {i}', (.06, .06, top - .08), (x, y, (top - .08) / 2), 'frame', bevel=.008)
            self.box(f'Foot {i}', (.42, .07, .05), (x, y, .025), 'frame', bevel=.01)

    def pose_copenhagen(self, p):
        self._hung_by_one(self.side_tip - .35 * p)
        self._on_forearm()
        self._hands_on_hips('r')

    # --- v-up ------------------------------------------------------------------------------------------

    def _v_body(self, p):
        roll = math.sin(math.pi * min(p * 1.05, 1) ** .72)
        lean = self.flat + (-46 - self.flat) * soft(p) ** 1.1
        self._floor_body(lean, (8 * p + 5 * roll, 12 * p + 9 * roll, 11 * p + 8 * roll), self.nod + 10 * p + 5 * roll)
        for s in 'lr':
            up = 1.5 + 52 * p
            self._leg_out(s, up + 2, up - 3, .060, 34)

    def build_vup(self):
        self._lie_down()
        self.exercise_mat(-1.02, 1.42)
        self.v_high, rest = [], self.floor_hip.z
        for i in range(7):                                          # the hips roll on the mat, as in the sit-up
            for _ in range(2):
                self._v_body(i / 6)
                self.floor_hip.z += .001 - self._lowest(('pelvis', .17))
            self.v_high.append(self.floor_hip.z)
        self.v_high[0] = rest

    def pose_vup(self, p):
        i = min(int(p * 6), 5)
        self.floor_hip.z = self.v_high[i] + (self.v_high[i + 1] - self.v_high[i]) * (p * 6 - i)
        self._v_body(p)
        sh, foot = self.head('upperarm_l'), self.head('foot_l')
        end = math.degrees(math.atan2(foot.y - sh.y, foot.z - sh.z)) if p > 0 else 0
        for s in 'lr':
            self._arm_up(s, 87 + (end - 87) * p)

    # --- oblique crunch --------------------------------------------------------------------------------

    # Lying with the knees dropped to the left: the right side is on top.
    DROP = 62                       # degrees the hips are rolled to the side

    def _dropped(self, p):
        self._floor_body(self.side_flat, (0, 0, 0), self.nod + 7 * p)
        self.turn('pelvis', Y, self.DROP)
        for n, k, a in (('spine_01', .34, 5), ('spine_02', .36, 13), ('spine_03', .30, 13)):
            self.turn(n, Y, -self.DROP * k + 4 * p)
            self.turn(n, X, a * (.42 + .58 * p))

    def _foot_along(self, s, shin, front, point):
        """The foot of a leg that lies anyhow: `shin` from knee to ankle, `front` the way the shin faces, `point` degrees stretched."""
        shin = Vector(shin).normalized()
        f = Vector(front)
        f = (f - shin * f.dot(shin)).normalized()
        r = Matrix((f.cross(shin), -f, -shin)).transposed() @ Matrix.Rotation(rad(point), 3, 'X')
        foot = self.pb(f'foot_{s}')
        m = (r @ foot.bone.matrix_local.to_3x3()).to_4x4()
        m.translation = foot.head
        foot.matrix = m
        self.pb(f'ball_{s}').matrix_basis.identity()
        update()

    def _dropped_legs(self):
        b = self.rig.data.bones
        c, a = b['thigh_l'].length, b['calf_l'].length
        way, back = Vector((math.sin(rad(52)), -math.cos(rad(52)), 0)), Vector((-math.sin(rad(42)), -math.cos(rad(42)), 0))
        for s, knee_z, foot_z, on in (('l', .066, .080, 0), ('r', .190, .166, .025)):
            hip = self.head(f'thigh_{s}')
            fall = knee_z + MAT - hip.z
            knee = hip + way * math.sqrt(c * c - fall * fall) + Z * fall
            drop = foot_z + MAT - knee.z
            ankle = knee + (back + way * on).normalized() * math.sqrt(a * a - drop * drop) + Z * drop
            self.limb(f'thigh_{s}', f'calf_{s}', ankle, knee - (hip + ankle) / 2)
            self._foot_along(s, ankle - knee, way, 24)

    def build_obliquecrunch(self):
        self._lie_down()
        self.nod = self._rest_head(self.flat, gap=.080)
        self.side_flat = self.flat
        for _ in range(8):                                          # hip and shoulder blades touch the mat together
            self._dropped(0)
            self.floor_hip.z += .001 - self._lowest(('pelvis', .20))
            self._dropped(0)
            self.side_flat -= math.degrees(self._lowest(('spine_03', .17)) / .42)
        self.side_flat += 3                                         # room for the arm behind the head
        self.exercise_mat(-.78, 1.02)

    def pose_obliquecrunch(self, p):
        self._dropped(p)
        self._dropped_legs()
        self._hands_behind_head('r')
        sh = self.head('upperarm_l')
        self.cup('l', Vector((sh.x + .570, sh.y + .02, MAT + .006)), -Z, Vector((1, -.05, 0)), Vector((0, .5, 1)), None)

    # --- russian twist ---------------------------------------------------------------------------------

    def build_bodytwist(self):
        self.floor_hip = Vector((0, 0, .1))
        for _ in range(3):
            self._twist_body(0)
            self.floor_hip.z += .001 - self._lowest(('pelvis', .17))
        self.exercise_mat(-.86, .90)

    def pose_bodytwist(self, p):
        """Heels on the mat. The hands stay in front of the breastbone, so the chest has to turn."""
        way = 1 - 2 * p
        axis = self._twist_body(way)
        self._feet_flat(.100, -.63)
        chest = self.on_chest()
        r = Matrix.Rotation(rad(8 * way), 3, axis) @ chest.to_3x3()
        c = chest @ Vector((0, 0, 1.22)) + r @ Vector((0, self.chest_front - .330, 0))
        for s, sx in (('l', 1), ('r', -1)):
            self.cup(s, c + r @ Vector((sx * .003, 0, 0)), r @ Vector((-sx, 0, 0)), r @ Vector((0, -1, .42)), r @ Vector((sx * .9, .20, -.80)), None)

    # --- toes to bar -----------------------------------------------------------------------------------

    def build_toestobar(self):
        self.build_legraise()
        self.bar_way = None

    def _bar_body(self, p):
        q, curl = soft(p), soft((p - .15) / .85)
        rest = self.rig.data.bones['upperarm_l'].head_local
        back = .02 + .24 * q                                        # the shoulders go behind the bar, the hips stay in front of them
        r = self.reach('l', .992)
        goal = Vector((0, back, self.BAR_HIGH - math.sqrt(r * r - (self.PULL_GRIP - rest.x + .01) ** 2 - back ** 2)))

        def body(hip):
            self.reset()
            self.trunk(hip, -2 - 8 * q - 60 * curl)
            for n, a in (('spine_01', 11), ('spine_02', 11), ('spine_03', 8)):
                self.turn(n, X, a * curl)
            self.turn('neck_01', X, 10 * curl)
            self.turn('head', X, 6 * curl)
            self.shrug(up=17 - 5 * q, lean=-6)
        self.shoulders_to(goal, body)

    def pose_toestobar(self, p):
        b = self.rig.data.bones
        long = b['thigh_l'].length + b['calf_l'].length
        if self.bar_way is None:                                    # where the ankles are when the toes touch the bar
            self._bar_body(1)
            hip = (self.head('thigh_l') + self.head('thigh_r')) / 2
            to = Vector((0, -.055, self.BAR_HIGH - .100)) - hip
            self.bar_way = math.degrees(math.atan2(-to.y, -to.z)) % 360, min(to.length / long, .995)
        self._bar_body(p)
        a1, k1 = self.bar_way
        a, k = 3 + (a1 - 3) * p, .994 + (k1 - .994) * soft((p - .45) / .55)
        way = Vector((0, -math.sin(rad(a)), -math.cos(rad(a))))
        for s, sx in (('l', 1), ('r', -1)):
            ankle = self.head(f'thigh_{s}') + way * long * k
            ankle.x = sx * .070
            self.leg(s, ankle, Vector((sx * .03, -math.cos(rad(a)), math.sin(rad(a)))), 34 - a + 6 * p, 3)
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), X * -sx, Vector((-sx * .02, -.06, 1)), Vector((sx * .8, -.3, -.55)), .8)

    # --- flutter kicks ---------------------------------------------------------------------------------

    def build_flutterkicks(self):
        self._lie_down()
        self.exercise_mat(-1.00, 1.06)

    KICKS = 3                       # there and back in one round

    def pose_flutterkicks(self, p):
        self._floor_body(self.flat, (0, 0, 0), self.nod)
        for s, sx in (('l', 1), ('r', -1)):
            up = 17 + 8.5 * sx * math.sin(2 * math.pi * self.KICKS * p)
            whip = 3.5 * sx * math.cos(2 * math.pi * self.KICKS * p)       # the shin comes a little after the thigh
            self._leg_out(s, up + 4 - whip * .3, up - 5 - whip, .075, 34)
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .290, sh.y - .520, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- l-sit -----------------------------------------------------------------------------------------

    LOW_BAR = .34

    def build_lsit(self):
        x, z = self.DIP_HALF, self.LOW_BAR
        for sx in (-1, 1):
            self.rod(f'Low bar {sx}', (sx * x, -.20, z), (sx * x, .20, z), .0190, 'steel')
            self.rod(f'Low grip {sx}', (sx * x, -.10, z), (sx * x, .10, z), .0205, 'rubber', bevel=.003)
            for y in (-.185, .185):
                self.box(f'Leg {sx}{y}', (.038, .038, z), (sx * x, y, z / 2 + .008), 'frame', bevel=.008)
                self.box(f'Foot {sx}{y}', (.26, .055, .035), (sx * x, y, .0175), 'frame', bevel=.008)

    def pose_lsit(self, p):
        """Straight arms, shoulders pushed down, the legs level. The hips stay a little behind the hands."""
        c, ax, kn = self.grip['l']
        ups = {s: Vector((sx * .40, .10, -1)) for s, sx in (('l', 1), ('r', -1))}
        wrist = Vector((self.DIP_HALF, 0, self.LOW_BAR)) - (frame3(-Y, ups['l'].normalized()) @ frame3(ax, kn).transposed()) @ c
        side = wrist.x - self.rig.data.bones['upperarm_l'].head_local.x
        r = self.reach('l', .994) - c.dot(kn)                      # only to the wrist: from there the fist goes down to the bar
        goal = Vector((0, wrist.y + .105, wrist.z + math.sqrt(r * r - .105 ** 2 - side ** 2)))

        def body(hip):
            self.reset()
            self.trunk(hip, -3 - .4 * p)
            for n, a in (('spine_01', 4), ('spine_02', 4), ('spine_03', 3), ('neck_01', 1), ('head', -2)):
                self.turn(n, X, a)
            self.shrug(up=-9, back=3)
        self.shoulders_to(goal, body)
        for s, sx in (('l', 1), ('r', -1)):
            self._leg_out(s, 3, -1, .070, 46)
            self.hold(s, Vector((sx * self.DIP_HALF, 0, self.LOW_BAR)), -Y, ups[s], Vector((sx * .3, 1, .05)))

    # --- bird dog --------------------------------------------------------------------------------------

    def _all_fours(self):
        self.reset()
        b = self.rig.data.bones
        self.trunk((0, .02, MAT + .056 + b['thigh_l'].length * .9985), self.level)
        self.turn('neck_01', X, -5)
        self.turn('head', X, -7)

    def build_birddog(self):
        b = self.rig.data.bones
        lo, hi = 70.0, 100.0
        for _ in range(16):
            self.level = (lo + hi) / 2
            self._all_fours()
            lo, hi = (self.level, hi) if self.head('upperarm_l').z > MAT + .032 + (b['upperarm_l'].length + b['lowerarm_l'].length) * .990 else (lo, self.level)
        self.exercise_mat(self.head('upperarm_l').y - .36, .74)

    def pose_birddog(self, p):
        """The left arm and the right leg reach out until they are level, the back does not move."""
        self._all_fours()
        b = self.rig.data.bones
        c, a = b['thigh_l'].length, b['calf_l'].length
        for s, sx, q in (('l', 1, 0), ('r', -1, p)):
            hip = self.head(f'thigh_{s}')
            t = rad(86 * q)                                         # the thigh goes back and up, the shin stays level
            knee = hip + Vector((0, math.sin(t), -math.cos(t))) * c * .9985
            if q == 0:
                knee.z = MAT + .056
            ankle = knee + Vector((0, 1, -.002 - .02 * q)).normalized() * a * .996
            self.leg(s, ankle, knee - (hip + ankle) / 2 + Vector((0, 0, -.004)), 168 - 58 * soft(q), 3)
        for s, sx, q in (('r', -1, 0), ('l', 1, p)):
            sh = self.head(f'upperarm_{s}')
            if q == 0:
                self.plant(s, Vector((sh.x, sh.y, MAT + .032)), -Y, Vector((sx * .5, 1, 0)))
                continue
            t = rad(93 * q)
            way = Vector((sx * .03, -math.sin(t), -math.cos(t)))
            long = (b['upperarm_l'].length + b['lowerarm_l'].length) * .990 * (1 - .10 * math.sin(math.pi * q))
            turn = soft(q / .6)
            self.plant(s, sh + way * long, -Y * (1 - turn) + way * turn, Vector((sx * .8, .6, -.1)))

    # --- hollow hold -----------------------------------------------------------------------------------

    def build_hollowhold(self):
        self._lie_down()
        self.exercise_mat(-1.00, 1.36)

    def pose_hollowhold(self, p):
        """A shallow bowl: the low back presses into the mat, shoulders and legs are just off it."""
        self._floor_body(self.flat, (3, 11 + .3 * p, 13 + .4 * p), self.nod + 13)
        for s in 'lr':
            self._leg_out(s, 18, 14, .055, 42)
            self._arm_up(s, 63)

    # --- dragon flag -----------------------------------------------------------------------------------

    FLAG_TOP, FLAG = .44, (66, 9)   # height of the bench; how steep the body is at the top and at the bottom

    def build_dragonflag(self):
        self._lie_down()
        self.floor_hip.z += self.FLAG_TOP - MAT
        self._floor_body(self.flat, (0, 0, 0), self.nod)
        self.flag_at, head = self.head('upperarm_l'), self.head('head').y
        self.flat_bench(0, self.flag_at.y - .92, head + .30, self.FLAG_TOP)

    def pose_dragonflag(self, p):
        """From the shoulder blades to the feet the body is one piece, only the upper back stays on the bench."""
        a = self.FLAG[0] + (self.FLAG[1] - self.FLAG[0]) * p

        def body(hip):
            self.floor_hip = hip
            self._floor_body(self.flat - a, (.05 * a, .22 * a, .44 * a), self.nod + .29 * a)
        self.shoulders_to(self.flag_at + Z * .024 * (1 - p), body)     # the rounded back needs a little more room
        for s, sx in (('l', 1), ('r', -1)):
            self._leg_out(s, a + 2, a - 2, .055, 40)
            sh = self.head(f'upperarm_{s}')
            self.cup(s, Vector((sx * .147, sh.y + .300, self.FLAG_TOP - .030)), X * -sx, Vector((-sx * .05, .30, -1)), Vector((sx * .45, -.30, 1)), self.loose)
