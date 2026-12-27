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
