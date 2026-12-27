# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises on the floor, on a bar and on parallel bars."""
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from scene import DOWN_FIRST, HOLD, MAT, UP_FIRST, X, Y, Z, flow, frame3, rad, soft, update

EXERCISES = {
    'pullup': dict(id='pull-up', name='Pull-up', equipment='Bodyweight', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=148, el=5, at=(0, .05, 1.30), dist=11.4, lens=95),
    'pushup': dict(id='push-up', name='Push-up', equipment='Bodyweight', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=58, el=17, at=(0, -.72, .32), dist=8.4, lens=95),
    'dip': dict(id='dip', name='Dip', equipment='Bodyweight', working=['chest'], helping=['triceps', 'front delts'],
        beats=DOWN_FIRST, az=44, el=6, at=(0, .02, 1.12), dist=10.0, lens=95),
    'plank': dict(id='plank', name='Plank', equipment='Bodyweight', working=['abs'], helping=['obliques'],
        beats=HOLD, az=56, el=9, at=(0, -.72, .28), dist=8.4, lens=95),
    'legraise': dict(id='hanging-leg-raise', name='Hanging leg raise', equipment='Bodyweight', working=['abs'], helping=[],
        beats=UP_FIRST, az=58, el=5, at=(0, -.16, 1.24), dist=11.4, lens=95),
    'chinup': dict(id='chin-up', name='Chin-up', equipment='Bodyweight', working=['lats'], helping=['biceps'],
        beats=UP_FIRST, az=140, el=5, at=(0, .05, 1.2), dist=11.4, lens=95),
    'widepullup': dict(id='wide-grip-pull-up', name='Wide-grip pull-up', equipment='Bodyweight', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=148, el=5, at=(0, .05, 1.3), dist=11.4, lens=95),
    'invertedrow': dict(id='inverted-row', name='Inverted row', equipment='Bodyweight', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=112, el=8, at=(0, .66, .54), dist=9.6, lens=92),
    'inclinepushup': dict(id='incline-push-up', name='Incline push-up', equipment='Bodyweight', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=56, el=15, at=(0, -.62, .52), dist=9.0, lens=95),
    'declinepushup': dict(id='decline-push-up', name='Decline push-up', equipment='Bodyweight', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=58, el=13, at=(0, -.62, .48), dist=9.4, lens=92),
    'kneepushup': dict(id='knee-push-up', name='Knee push-up', equipment='Bodyweight', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=58, el=15, at=(0, -.24, .3), dist=8.4, lens=95),
    'diamondpushup': dict(id='diamond-push-up', name='Diamond push-up', equipment='Bodyweight', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=66, el=15, at=(0, -.72, .32), dist=8.4, lens=95),
    'benchdip': dict(id='bench-dip', name='Bench dip', equipment='Bodyweight', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=112, el=11, at=(0, -.42, .52), dist=8.8, lens=95),
    'backext': dict(id='back-extension', name='Back extension', equipment='Bodyweight', working=['lower back'], helping=['glutes', 'hamstrings'],
        beats=DOWN_FIRST, az=122, el=12, at=(0, -.05, .78), dist=9.4, lens=92),
    'bodysquat': dict(id='bodyweight-squat', name='Squat', equipment='Bodyweight', working=['quads'], helping=['glutes'],
        beats=DOWN_FIRST, az=58, el=9, at=(0, -.1, .86), dist=8.2, lens=95),
    'bodylunge': dict(id='bodyweight-lunge', name='Lunge', equipment='Bodyweight', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, -.36, .84), dist=9.0, lens=95),
    'glutebridge': dict(id='glute-bridge', name='Glute bridge', equipment='Bodyweight', working=['glutes'], helping=['hamstrings'],
        beats=UP_FIRST, az=66, el=12, at=(0, .06, .24), dist=8.0, lens=95),
    'burpee': dict(id='burpee', name='Burpee', equipment='Bodyweight', working=['chest', 'quads'], helping=['triceps', 'front delts', 'glutes', 'abs', 'calves'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=64, el=8, at=(0, .18, 1.22), dist=15.4, lens=95, keys=49),
}


G = 9.81


class Bodyweight:
    # --- push-up ------------------------------------------------------------------------------------

    TIPTOE = 66                     # how far the shoes stand on their tips
    LEAN_TOP = (62.0, 80.0)         # the lean with straight arms is somewhere in here

    def build_pushup(self):
        mat = .010
        self.box('Mat', (.72, 1.95, mat), (0, -.74, mat / 2), 'frame', bevel=.004)
        self.reset()
        b = self.rig.data.bones
        self.rest_ankle = Vector((0, b['foot_l'].head_local.y, b['foot_l'].head_local.z))
        tip = Vector((0, self.rest_ankle.y - .190, .012))
        self.sole = .014
        self.ankle = Matrix.Rotation(rad(self.TIPTOE), 3, 'X') @ (self.rest_ankle - tip) + Vector((0, 0, .016 + mat + self.sole))
        self.hand = Vector((.315, 0, .032 + mat))
        self._push_range(.030 + mat)

    def _push_range(self, gap, ahead=.045):
        """From the chest `gap` above the floor up to nearly straight arms, the shoulders `ahead` of the wrists."""
        self.reset()
        b, co = self.rig.data.bones, self.torso()
        chest = self.head('upperarm_l').y - float(co[(abs(co[:, 2] - 1.33) < .06) & (abs(co[:, 0]) < .15), 1].min())
        arm = (b['upperarm_l'].length + b['lowerarm_l'].length) * .994
        self.lean_low = self._prone(chest + gap)
        lo, hi = self.LEAN_TOP
        for _ in range(20):                                         # up until the elbows are nearly straight
            self.lean_top = (lo + hi) / 2
            self._plank(self.lean_top)
            self.shrug(back=-6, lean=self.lean_top)
            sh = self.head('upperarm_l')
            self.hand.y = sh.y + ahead
            lo, hi = (lo, self.lean_top) if (sh - self.hand).length < arm else (self.lean_top, hi)

    def _prone(self, height):
        """The lean of the straight body that brings the shoulder joints to this height."""
        lo, hi = 60.0, 100.0
        v = self.rig.data.bones['upperarm_l'].head_local - self.rest_ankle
        for _ in range(40):
            mid = (lo + hi) / 2
            z = (self.ankle + Matrix.Rotation(rad(mid), 3, 'X') @ v).z
            lo, hi = (mid, hi) if z > height else (lo, mid)
        return mid

    def _plank(self, lean):
        self.reset()
        self.trunk(self.ankle + Matrix.Rotation(rad(lean), 3, 'X') @ (self.hip0 - self.rest_ankle), lean)
        self.turn('neck_01', X, -4)
        self.turn('head', X, -6)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.ankle + X * sx * .125, Vector((0, -.2, -1)), self.TIPTOE)

    def pose_pushup(self, p):
        lean = self.lean_top + (self.lean_low - self.lean_top) * p
        self._plank(lean)
        self.shrug(back=-6 + 14 * p, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.plant(s, Vector((sx * self.hand.x, self.hand.y, self.hand.z)), Vector((-sx * .10, -1, 0)), Vector((sx * .80, .85, .25)))

    # --- pull-up ------------------------------------------------------------------------------------

    PULL_GRIP, BAR_HIGH = .315, 2.30
    PULL_SLEEVE = (.22, .44)        # the rubber on the bar, from the middle
    PULL_BEHIND = .155              # how far the shoulders go back on the way up, so that the face passes the bar

    def build_pullup(self):
        z = self.BAR_HIGH
        self.rod('Pull-up bar', (-.66, 0, z), (.66, 0, z), .0155, 'steel')
        for sx in (-1, 1):
            self.box(f'Upright {sx}', (.06, .07, z + .06), (sx * .66, .0, (z + .06) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.08, 1.10, .05), (sx * .66, .0, .025), 'frame', bevel=.01)
            self.rod(f'Grip {sx}', (sx * self.PULL_SLEEVE[0], 0, z), (sx * self.PULL_SLEEVE[1], 0, z), .0175, 'rubber', bevel=.002)
            self.box(f'End {sx}', (.012, .075, .045), (sx * .696, 0, z), 'accent', bevel=.004)
        self.box('Cross', (1.26, .06, .05), (0, .48, .03), 'frame', bevel=.01)

    def pose_pullup(self, p):
        self._pull_body(p)
        z = self.BAR_HIGH
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.80 - .15 * p), -.30 + .30 * p, -.55 - .35 * p))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, z)), X * -sx, Vector((-sx * .02, -.06, 1)), pole, .8)

    PULL_FEET = .20, -.80           # behind and below the hips

    def _pull_body(self, p):
        self.reset()
        lean = -3 - 11 * p
        up = 20 * (1 - p) ** 1.2 - 5 * p
        z, r = self.BAR_HIGH, self.reach('l', .992)
        # Put the shoulders where the arms need them: long at the bottom, chin over the bar at the top.
        rest = self.rig.data.bones['upperarm_l'].head_local
        hang = z - math.sqrt(r * r - (self.PULL_GRIP - rest.x + .01) ** 2)
        goal = Vector((0, .03 + self.PULL_BEHIND * p ** 1.15, hang + (z - .105 - hang) * p))
        self.trunk((0, 0, 1.0), lean)
        self.shrug(up=up, back=12 * p, lean=lean)
        sh = self.head('upperarm_l')
        hip = Vector((0, goal.y - sh.y, 1.0 + goal.z - sh.z))
        self.reset()
        self.trunk(hip, lean)
        self.shrug(up=up, back=12 * p, lean=lean)
        self.turn('head', X, -4 - 6 * p)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, hip + Vector((sx * .115, *self.PULL_FEET)), Vector((sx * .05, -1, 0)), 48)

    # --- forearm plank ------------------------------------------------------------------------------

    def build_plank(self):
        mat = .010
        self.box('Mat', (.72, 1.95, mat), (0, -.74, mat / 2), 'frame', bevel=.004)
        self.reset()
        b = self.rig.data.bones
        self.rest_ankle = Vector((0, b['foot_l'].head_local.y, b['foot_l'].head_local.z))
        tip = Vector((0, self.rest_ankle.y - .190, .012))
        self.ankle = Matrix.Rotation(rad(self.TIPTOE), 3, 'X') @ (self.rest_ankle - tip) + Vector((0, 0, .030 + mat))
        self.elbow_z = .066 + mat                                   # half the thickness of a resting forearm
        self.lean_top = self._prone(self.elbow_z + b['upperarm_l'].length * .995)
        self._plank(self.lean_top)
        self.elbow_y = self.head('upperarm_l').y

    def pose_plank(self, p):
        self._plank(self.lean_top)
        self.turn('spine_01', X, -.5 * p)
        self.turn('spine_03', X, .8 * p)
        self.shrug(back=-8, lean=self.lean_top)
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            l = self.pb(f'lowerarm_{s}').bone.length
            elbow = Vector((sh.x, self.elbow_y, self.elbow_z))
            wrist = elbow + Vector((-sx * .30, -1, -.13)).normalized() * l        # fist and elbow both rest on the mat
            _, ax, kn = self.grip[s]
            self.fingers(s, self.fist)
            self.limb(f'upperarm_{s}', f'lowerarm_{s}', wrist, Vector((sx * .02, .12, -1)))
            ha = self.pb(f'hand_{s}')
            m = (frame3(Z, (wrist - elbow)) @ frame3(ax, kn).transposed()).to_4x4()      # fists upright
            m.translation = ha.head
            ha.matrix = m
            update()

    DIP_HALF, DIP_HIGH = .275, 1.22

    # --- dip ----------------------------------------------------------------------------------------

    def build_dip(self):
        x, z = self.DIP_HALF, self.DIP_HIGH
        for sx in (-1, 1):
            self.rod(f'Dip bar {sx}', (sx * x, -.30, z), (sx * x, .56, z), .0190, 'steel')
            self.rod(f'Dip grip {sx}', (sx * x, -.09, z), (sx * x, .09, z), .0205, 'rubber', bevel=.003)
            self.rod(f'Dip tip {sx}', (sx * x, -.312, z), (sx * x, -.296, z), .0215, 'accent', bevel=.003)
            self.box(f'Upright {sx}', (.06, .08, z + .03), (sx * x, .56, (z + .03) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.07, 1.00, .05), (sx * x, .22, .025), 'frame', bevel=.01)
        self.box('Cross low', (2 * x, .06, .05), (0, .56, .36), 'frame', bevel=.01)
        self.box('Cross floor', (2 * x, .07, .05), (0, .69, .026), 'frame', bevel=.01)

    def _dip(self, p, lean, wide):
        """Shoulders over the hands at the top, upper arms level with the floor at the bottom."""
        b = self.rig.data.bones
        ups = {s: Vector((sx * (.40 - .55 * wide * p), 0, -1)) for s, sx in (('l', 1), ('r', -1))}      # the fists roll with the forearms
        c, ax, kn = self.grip['l']
        at = Vector((self.DIP_HALF, 0, self.DIP_HIGH))
        wrist = at - (frame3(-Y, ups['l'].normalized()) @ frame3(ax, kn).transposed()) @ c
        up, fore = rad(4 + 82 * p), rad(3 + 9 * p)
        goal = wrist + Vector((0, math.sin(fore), math.cos(fore))) * b['lowerarm_l'].length * .998
        goal += Vector((0, -math.sin(up), math.cos(up))) * b['upperarm_l'].length * (.998 - .10 * wide * p)

        def body(hip):
            self.reset()
            self.trunk(hip, lean)
            self.turn('neck_01', X, -.18 * lean)
            self.turn('head', X, -.22 * lean)
            self.shrug(up=-5 + 9 * p, back=2 + 8 * p, lean=lean)
        self.shoulders_to(goal, body)
        hip = (self.head('thigh_l') + self.head('thigh_r')) / 2
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, hip + Vector((sx * .100, .30, -.66)), Vector((sx * .04, -1, -.2)), 62)
            pole = Vector((sx * (.15 + wide * p), 1, .10))
            self.hold(s, Vector((sx * self.DIP_HALF, 0, self.DIP_HIGH)), -Y, ups[s], pole)

    def pose_dip(self, p):
        self._dip(p, 20 + 14 * p, .42)

    HANG_LEGS = staticmethod(lambda p: (3 + 95 * p, -5 + 92 * p))   # thigh and shin from hanging, nearly straight knees

    # --- hanging leg raise --------------------------------------------------------------------------

    def build_legraise(self):
        self.PULL_GRIP, self.PULL_SLEEVE = .245, (.14, .35)
        self.build_pullup()

    def pose_legraise(self, p):
        q = soft(p)
        curl = soft((p - .35) / .65)                                # past the first third the hips tilt up as well
        rest = self.rig.data.bones['upperarm_l'].head_local
        r = self.reach('l', .992)
        goal = Vector((0, .02 + .05 * q, self.BAR_HIGH - math.sqrt(r * r - (self.PULL_GRIP - rest.x + .01) ** 2)))
        lean = -2 - 6 * q - 26 * curl

        def body(hip):
            self.reset()
            self.trunk(hip, lean)
            for n, a in (('spine_01', 9), ('spine_02', 8), ('spine_03', 6)):
                self.turn(n, X, a * curl)
            self.turn('neck_01', X, 6 * curl)
            self.shrug(up=17, lean=-6)
        self.shoulders_to(goal, body)
        b = self.rig.data.bones
        for s, sx in (('l', 1), ('r', -1)):
            thigh, shin = (rad(a) for a in self.HANG_LEGS(p))
            hip = self.head(f'thigh_{s}')
            way = lambda a: Vector((0, -math.sin(a), -math.cos(a)))
            ankle = hip + way(thigh) * b['thigh_l'].length + way(shin) * b['calf_l'].length
            ankle.x = sx * .075
            self.leg(s, ankle, Vector((sx * .03, -math.cos(thigh), math.sin(thigh))), 28 - math.degrees(shin), 3)
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), X * -sx, Vector((-sx * .02, -.06, 1)), Vector((sx * .8, -.3, -.55)), .8)

    # --- used by several of the following --------------------------------------------------------------

    def _on_heel(self, tip):
        """How high the ankle is when the foot stands on its heel, toes up by `tip` degrees."""
        a, z0 = rad(-tip), self.rig.data.bones['foot_l'].head_local.z
        return -float((self.shoe[:, 0] * math.sin(a) + (self.shoe[:, 1] - z0) * math.cos(a)).min())

    HEEL_TIP = 24

    # --- chin-up ---------------------------------------------------------------------------------------

    def build_chinup(self):
        self.PULL_GRIP, self.PULL_SLEEVE = .205, (.10, .31)
        self.PULL_FEET = .34, -.70
        self.BAR_HIGH = 2.14                                        # higher up the turned fingers would not fit into the files: 3 m is the limit
        self.build_pullup()

    def pose_chinup(self, p):
        self._pull_body(p)
        for s, sx in (('l', 1), ('r', -1)):                         # palms face the lifter, elbows come down in front
            pole = Vector((sx * (.45 - .20 * p), -.80 + .35 * p, -.25 - .75 * p))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), X * sx, Vector((0, -.06, 1)), pole, .8)

    # --- wide-grip pull-up -----------------------------------------------------------------------------

    def build_widepullup(self):
        self.PULL_GRIP, self.PULL_SLEEVE = .425, (.33, .54)
        self.build_pullup()

    def pose_widepullup(self, p):
        self._pull_body(p)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.90 - .15 * p), -.22 + .22 * p, -.55 - .45 * p))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), X * -sx, Vector((-sx * .06, -.05, 1)), pole, .8)

    # --- inverted row ----------------------------------------------------------------------------------

    ROW_BAR, ROW_HALF, ROW_TOUCH = .900, .330, 1.315                # the bar's height, half the grip, where the chest meets it on the standing figure

    def _hung_body(self, up, p=0.0):
        """Straight from the heels to the head, face up, `up` degrees above the floor."""
        self.reset()
        lean = up - 90
        ankle = Vector((0, 0, self._on_heel(self.HEEL_TIP) + .002))
        self.trunk(ankle + Matrix.Rotation(rad(lean), 3, 'X') @ (self.hip0 - self.sole0), lean)
        self.turn('neck_01', X, 5)
        self.turn('head', X, 5)
        self.shrug(back=-9 + 27 * soft(p), lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .115, Vector((sx * .2, -.3, 1)), -self.HEEL_TIP, 7)

    def build_invertedrow(self):
        self._shoe_side()
        b = self.rig.data.bones
        self.sole0 = Vector((0, b['foot_l'].head_local.y, b['foot_l'].head_local.z))
        self.reset()
        co = np.array([v.co for v in self.body.data.vertices])
        front = float(co[(abs(co[:, 0]) < .20) & (abs(co[:, 2] - self.ROW_TOUCH) < .03), 1].min()) - .0142 - .006
        spot = Vector((0, front, self.ROW_TOUCH))
        lo, hi = 10.0, 60.0
        for _ in range(20):                                         # up until the chest meets the bar
            mid = (lo + hi) / 2
            self._hung_body(mid, 1)
            at = self.on_chest() @ spot
            lo, hi = (mid, hi) if at.z < self.ROW_BAR else (lo, mid)
        self.hung = [0, lo]
        self.hung_bar = Vector((0, at.y, self.ROW_BAR))
        lo, hi = 4.0, self.hung[1]
        far = self.reach('l', .990)
        for _ in range(20):                                         # down until the arms are long
            mid = (lo + hi) / 2
            self._hung_body(mid, 0)
            lo, hi = (mid, hi) if (self.hung_bar + X * self.ROW_HALF - self.head('upperarm_l')).length > far else (lo, mid)
        self.hung[0] = hi
        y, z = self.hung_bar.y, self.ROW_BAR
        self.rod('Bar', (-.655, y, z), (.655, y, z), .0142, 'steel')
        for sx in (-1, 1):
            self.rod(f'Sleeve {sx}', (sx * .655, y, z), (sx * .86, y, z), .025, 'steel', bevel=.002)
            self.rod(f'Collar {sx}', (sx * .640, y, z), (sx * .668, y, z), .037, 'steel', bevel=.004)
            self.box(f'Upright {sx}', (.05, .06, 1.30), (sx * .555, y + .052, .65), 'frame', bevel=.008)
            self.box(f'Hook {sx}', (.05, .085, .022), (sx * .555, y - .004, z - .025), 'accent', bevel=.005)
            self.box(f'Hook lip {sx}', (.05, .018, .05), (sx * .555, y - .046, z - .010), 'accent', bevel=.005)
            self.box(f'Upright foot {sx}', (.07, .80, .05), (sx * .555, y + .05, .025), 'frame', bevel=.01)
        self.box('Upright cross', (1.06, .06, .05), (0, y + .42, .026), 'frame', bevel=.01)

    def pose_invertedrow(self, p):
        self._hung_body(self.hung[0] + (self.hung[1] - self.hung[0]) * p, p)
        for s, sx in (('l', 1), ('r', -1)):
            up = self.hung_bar - self.head(f'upperarm_{s}')
            self.hold(s, self.hung_bar + X * sx * self.ROW_HALF, X * -sx, up, Vector((sx * .70, .35, -.75)), .9)

    # --- incline push-up -------------------------------------------------------------------------------

    def build_inclinepushup(self):
        self.TIPTOE = 58
        self.build_pushup()
        for o, _ in self.gear:                                      # the mat is only under the feet
            o.scale, o.location = (1, .36, 1), (0, .12, 0)
        top = self.incline_top = .43
        front = float(min(v.y for v in (self.body.data.vertices[i].co for i in range(len(self.body.data.vertices))) if abs(v.x) < .12 and abs(v.z - 1.27) < .02))
        spot = Vector((0, front, 1.27))                             # the lower half of the chest comes down between the hands
        lo, hi = 50.0, 90.0
        for _ in range(24):
            self.lean_low = (lo + hi) / 2
            self._plank(self.lean_low)
            at = self.on_chest() @ spot
            lo, hi = (self.lean_low, hi) if at.z > top + .030 else (lo, self.lean_low)
        self.hand = Vector((.315, at.y + .055, top + .030))
        b = self.rig.data.bones
        arm = (b['upperarm_l'].length + b['lowerarm_l'].length) * .994
        lo, hi = 35.0, self.lean_low
        for _ in range(24):                                         # up until the elbows are nearly straight
            self.lean_top = (lo + hi) / 2
            self._plank(self.lean_top)
            self.shrug(back=-6, lean=self.lean_top)
            lo, hi = (self.lean_top, hi) if (self.head('upperarm_l') - self.hand).length > arm else (lo, self.lean_top)
        self._bench_behind(at.y - .090, top)               # behind its edge the body slopes down

    def pose_inclinepushup(self, p):
        self.pose_pushup(p)

    # --- decline push-up -------------------------------------------------------------------------------

    def build_declinepushup(self):
        top, self.TIPTOE = .43, 78
        self.build_pushup()
        for o, _ in self.gear:                                      # the mat is only under the hands
            o.scale = (1, .42, 1)
            mat = o
        self.ankle.z += top - .010
        b = self.rig.data.bones
        arm = (b['upperarm_l'].length + b['lowerarm_l'].length) * .994
        lo, hi = 80.0, 125.0
        for _ in range(24):                                         # down until the upper chest is just above the floor
            self.lean_low = (lo + hi) / 2
            self._plank(self.lean_low)
            low = self._lowest(('spine_03', .24))
            lo, hi = (self.lean_low, hi) if low > .030 else (lo, self.lean_low)
        sh = self.head('upperarm_l')
        self.hand = Vector((.315, sh.y + .075, .032 + .010))
        mat.location = (0, self.hand.y - .16 + .74 * .42, 0)
        lo, hi = 70.0, self.lean_low
        for _ in range(24):                                         # up until the elbows are nearly straight
            self.lean_top = (lo + hi) / 2
            self._plank(self.lean_top)
            self.shrug(back=-6, lean=self.lean_top)
            lo, hi = (self.lean_top, hi) if (self.head('upperarm_l') - self.hand).length > arm else (lo, self.lean_top)
        self._bench_behind(.060, top)

    def pose_declinepushup(self, p):
        self.pose_pushup(p)

    # --- knee push-up ----------------------------------------------------------------------------------

    def build_kneepushup(self):
        b = self.rig.data.bones
        self.box('Mat', (.72, 1.75, MAT), (0, -.36, MAT / 2), 'frame', bevel=.004)
        self.rest_ankle = Vector((0, *b['calf_l'].head_local.yz))   # the straight body turns about the knees
        self.ankle = Vector((0, 0, .056 + MAT))
        self._plank, self.LEAN_TOP = self._knee_plank, (45.0, 80.0)
        self.hand = Vector((.315, 0, .032 + MAT))
        self._push_range(.030 + MAT)

    def _knee_plank(self, lean):
        self.reset()
        self.trunk(self.ankle + Matrix.Rotation(rad(lean), 3, 'X') @ (self.hip0 - self.rest_ankle), lean)
        self.turn('neck_01', X, -4)
        self.turn('head', X, -6)
        calf = self.rig.data.bones['calf_l'].length * .994
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.ankle + Vector((sx * .110, calf, .002)), Vector((0, -1, -.6)), 168)

    def pose_kneepushup(self, p):
        self.pose_pushup(p)

    # --- diamond push-up -------------------------------------------------------------------------------

    def build_diamondpushup(self):
        self.build_pushup()
        self.hand = Vector((.092, 0, .032 + MAT))
        self._push_range(.052 + MAT, .100)                          # the chest comes down onto the backs of the hands

    def pose_diamondpushup(self, p):
        lean = self.lean_top + (self.lean_low - self.lean_top) * p
        self._plank(lean)
        self.shrug(back=-8 + 12 * p, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):                         # thumbs and index fingers meet, the elbows go back along the ribs
            self.plant(s, Vector((sx * self.hand.x, self.hand.y, self.hand.z)), Vector((-sx * .62, -1, 0)), Vector((sx * .62, 1, .25)))

    # --- bench dip -------------------------------------------------------------------------------------

    PALM = Vector((.205, -.045, .434))      # the heel of the hand is on the bench, the fingers reach over its edge

    def _seat_low(self, p):
        """The trunk between the arms: at the bottom the hips are close to the bench."""
        b = self.rig.data.bones
        wrist = self.PALM + Vector((0, .070, .022))
        fore, up = rad(-3 + 9 * p), rad(17 + 46 * p)
        goal = wrist + Vector((0, math.sin(fore), math.cos(fore))) * b['lowerarm_l'].length * .998
        goal += Vector((0, -math.sin(up), math.cos(up))) * b['upperarm_l'].length * .996
        lean = -23 + 29 * p ** .75                                       # with long legs the hips swing on an arc around the heels

        def body(hip):
            self.reset()
            self.trunk(hip, lean)
            self.turn('neck_01', X, -.25 * lean)
            self.turn('head', X, -.35 * lean)
            self.shrug(up=-6 + 14 * p, back=4 + 10 * p, lean=lean)
        self.shoulders_to(goal, body)

    def build_benchdip(self):
        self._bench_behind(.09)
        self._shoe_side()
        self.heel = self._on_heel(self.HEEL_TIP)
        b = self.rig.data.bones
        long = (b['thigh_l'].length + b['calf_l'].length) * .9965
        ys = []
        for p in (0, .25, .5, .75, 1):                              # as far away as straight legs allow at the top
            self._seat_low(p)
            hip = self.head('thigh_l')
            ys.append(hip.y - math.sqrt(long ** 2 - (hip.z - self.heel) ** 2 - .03 ** 2))
        self.heel_y = max(ys)

    def pose_benchdip(self, p):
        self._seat_low(p)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * .110, self.heel_y, self.heel)), Vector((sx * .10, -.3, 1)), -self.HEEL_TIP, 6)
            self.cup(s, Vector((sx * self.PALM.x, self.PALM.y, self.PALM.z)), -Z, -Y, Vector((sx * .22, 1, .15)), self.loose)

    # --- back extension --------------------------------------------------------------------------------

    HYPER = 45

    def _hyper_body(self, p):
        self.reset()
        lean = self.HYPER - 1 + 74 * p
        self.trunk(self.hyper_hip, lean)
        self.turn('neck_01', X, -3)
        self.turn('head', X, -5)
        self.shrug(back=-10, lean=lean)
        b = self.rig.data.bones
        long = (b['thigh_l'].length + b['calf_l'].length) * .9975
        way = Matrix.Rotation(rad(self.HYPER), 3, 'X') @ -Z
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.head(f'thigh_{s}') + (way * long + X * sx * .015), Matrix.Rotation(rad(self.HYPER), 3, 'X') @ -Y, self.HYPER, 4)

    HYPER_GRIPS = True

    def build_backext(self):
        self.hyper_hip = Vector((0, -.10, .955))
        self._hyper_body(0)
        r = Matrix.Rotation(rad(self.HYPER), 3, 'X')
        up, front = r @ Z, r @ -Y
        co = self.torso()
        rel = co - np.array(self.hyper_hip)
        u, f = rel @ np.array(up), rel @ np.array(front)
        on = lambda a, b: self.hyper_hip + up * a + front * b
        thigh = float(f[(abs(u + .15) < .09) & (abs(co[:, 0]) > .04)].max())
        for sx in (-1, 1):                                          # two pads, just below the hip bones
            self.box(f'Hip pad {sx}', (.150, .075, .215), on(-.155, thigh + .034) + X * sx * .092, 'pad', self.HYPER, bevel=.026)
        self.box('Pad plate', (.30, .025, .17), on(-.155, thigh + .083), 'frame', self.HYPER, bevel=.008)
        ankle = self.head('foot_l') - X * self.head('foot_l').x
        a = (ankle - self.hyper_hip).dot(up)
        shoe = float(max(-f[(abs(u - a - .075) < .05)]))
        self.rod('Heel roller', on(a + .075, -shoe - .040) - X * .24, on(a + .075, -shoe - .040) + X * .24, .042, 'pad', bevel=.014)
        self.rod('Heel axle', on(a + .075, -shoe - .040) - X * .265, on(a + .075, -shoe - .040) + X * .265, .012, 'steel')
        z0 = self.rig.data.bones['foot_l'].head_local.z
        sole = on(a - z0 - .016, .055)
        self.box('Foot plate', (.46, .34, .030), sole, 'frame', self.HYPER, bevel=.008)
        self.box('Foot grip', (.42, .30, .006), sole + up * .014, 'rubber', self.HYPER, bevel=.002)
        # One beam from the foot plate up to the pads, on two feet.
        lo, hi = on(a - .10, .20), on(-.10, thigh + .125)
        mid = (lo + hi) / 2
        d = hi - lo
        self.box('Beam', (.07, .06, d.length), mid, 'frame', math.degrees(math.atan2(-d.y, d.z)), bevel=.01)
        for sx in (-1, 1):
            roll = on(a + .075, -shoe - .040) + X * sx * .255
            self.rod(f'Heel arm {sx}', roll, on(a - z0 - .010, .10) + X * sx * .215, .013, 'steel', seg=12)
            if self.HYPER_GRIPS:
                grip = on(.03, thigh + .115) + X * sx * .268
                self.rod(f'Side grip {sx}', grip, grip + front * .13, .0165, 'rubber', bevel=.002)
                self.rod(f'Side grip arm {sx}', on(-.12, thigh + .10) + X * sx * .05, grip, .012, 'steel', seg=12)
        self.box('Post', (.07, .07, hi.z - .05), (0, hi.y - .01, (hi.z - .05) / 2), 'frame', bevel=.01)
        self.box('Floor rail', (.08, lo.y - hi.y + .34, .055), (0, (lo.y + hi.y) / 2 + .02, .0275), 'frame', bevel=.01)
        self.box('Floor front', (.60, .08, .05), (0, hi.y - .12, .025), 'frame', bevel=.01)
        self.box('Floor back', (.60, .08, .05), (0, lo.y + .17, .025), 'frame', bevel=.01)
        self.box('Low post', (.06, .06, max(lo.z - .02, .04)), (0, lo.y - .02, max(lo.z - .02, .04) / 2), 'frame', bevel=.008)

    def pose_backext(self, p):
        self._hyper_body(p)
        self._hands_on_ribs()

    # --- squat -----------------------------------------------------------------------------------------

    def build_bodysquat(self):
        self.box('Mat', (.92, .92, .004), (0, -.06, .002), 'frame', bevel=.0015)
        self.UPRIGHT = (4, -1)
        self.bar_rest = Vector((0, -.040, 1.36))                    # the weight of trunk and stretched arms, to balance over the feet

    def pose_bodysquat(self, p):
        self._squat_body(p)
        self.shrug(back=-8, lean=self.lean)
        b = self.rig.data.bones
        long = (b['upperarm_l'].length + b['lowerarm_l'].length) * .990
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((-sx * .03, -1, .02)).normalized()
            self.plant(s, self.head(f'upperarm_{s}') + d * long, d, Vector((sx * .8, 0, -.6)))

    # --- lunge -----------------------------------------------------------------------------------------

    def build_bodylunge(self):
        self.box('Mat', (.80, 1.75, .004), (0, -.42, .002), 'frame', bevel=.0015)
        self._shoe_side()

    def pose_bodylunge(self, p):
        self._lunge_body(p)
        self._hands_on_hips()

    # --- glute bridge ----------------------------------------------------------------------------------

    def build_glutebridge(self):
        self._lie_down()
        self.exercise_mat(-.82, 1.02)
        b = self.rig.data.bones
        c, knee = b['thigh_l'].length, b['calf_l'].length + b['foot_l'].head_local.z + MAT
        self.pivot_y = self.pb('spine_03').tail.y - .02             # the shoulder blades carry the trunk and stay where they are
        lo, hi = 10.0, 45.0
        for _ in range(10):                                         # up until the hips are on the line from shoulders to knees
            self.rise = (lo + hi) / 2
            self._bridge_body(1, 0)
            hip, sh = self.head('thigh_l'), self.head('upperarm_l')
            self.heels = hip.y - math.sqrt(c * c - (knee - hip.z) ** 2)
            on_line = sh.z + (knee - sh.z) * (sh.y - hip.y) / (sh.y - self.heels)
            lo, hi = (self.rise, hi) if hip.z < on_line else (lo, self.rise)
        self.nods = [self.nod]
        for i in range(1, 7):
            self.nods.append(self._rest_head_at(i / 6))

    def _rest_head_at(self, p):
        lo, hi = -10.0, 80.0
        for _ in range(8):
            mid = (lo + hi) / 2
            self._bridge_body(p, mid)
            lo, hi = (lo, mid) if self._lowest(('head', .16)) > .001 else (mid, hi)
        return mid

    def _bridge_body(self, p, nod):
        up = self.rise * p
        low, chest, *_ = self.fit['lie']
        curl = (-low * p, 0, -chest * .5 * p + .20 * up)
        self.floor_hip = Vector((0, 0, .1 + .2 * p))
        self._floor_body(self.flat - up, curl, nod)
        d = self.pivot_y - (self.pb('spine_03').tail.y - .02)
        self.floor_hip += Vector((0, d, .008 + .016 * soft(2 * p) - self._lowest(('spine_03', .19), ('clavicle_l', .10))))
        self._floor_body(self.flat - up, curl, nod)

    def pose_glutebridge(self, p):
        self._bridge_body(p, float(np.interp(p, np.linspace(0, 1, 7), self.nods)))
        self._feet_flat(.150, self.heels, .10)
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .315, sh.y - .520, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- burpee ----------------------------------------------------------------------------------------

    def _whole(self, hip, lean, feet, spine=(0, 0, 0), look=(-.25, -.30), flying=False, half=.110, knees=(.14, -1, -.05)):
        """Trunk and legs. feet: for each side the ankle, how the foot is tipped and how far its toes bend."""
        b = self.rig.data.bones
        far, side = (b['thigh_l'].length + b['calf_l'].length) * .9965, half - b['thigh_l'].head_local.x
        hip = Vector(hip)
        if not flying:                                              # never higher than the legs reach
            hip.z = min([hip.z] + [q.z + math.sqrt(max(far * far - side * side - (hip.y - q.y) ** 2, .01)) for q, _, _ in feet.values()])
        self.reset()
        self.trunk(hip, lean)
        for n, a in zip(('spine_01', 'spine_02', 'spine_03'), spine):
            self.turn(n, X, a)
        self.turn('neck_01', X, look[0] * lean)
        self.turn('head', X, look[1] * lean)
        for s, sx in (('l', 1), ('r', -1)):
            q, tip, toes = feet[s]
            self.leg(s, Vector((sx * half, q.y, q.z)), Vector((sx * knees[0], *knees[1:])), tip, 8)
            self.bend_toes(s, -toes)

    def _standing(self):
        """How high the hips are above long legs."""
        b = self.rig.data.bones
        return b['foot_l'].head_local.z + (b['thigh_l'].length + b['calf_l'].length) * .9945

    @staticmethod
    def _thumb_side(sx, a):
        """Thumbs forward when the arm hangs, up when it points forward, back when it is overhead."""
        return Vector((-sx * .4, -math.cos(a), math.sin(a)))

    BURPEE, BURPEE_ROUND, HANDS_AT = 4.5, 5.08, -.40

    def build_burpee(self):
        self.TIPTOE = 58
        self.box('Mat', (.92, 2.20, .004), (0, .34, .002), 'frame', bevel=.0015)
        z0 = self.rig.data.bones['foot_l'].head_local.z
        self.reset()
        self.rest_ankle = self.head('foot_l') * 1
        self.rest_ankle.x = 0
        self.ankle = self._rolled(self.TIPTOE) + Vector((0, 0, z0))
        self.hand = Vector((.290, 0, .032))
        self._push_range(.030)
        d = self.HANDS_AT - self.hand.y
        self.long_body = []
        for lean in (self.lean_top, self.lean_low):
            self._plank(lean)
            self.long_body.append(((self.head('thigh_l') + self.head('thigh_r')) / 2 + Y * d, lean))
        self.back_at = d

    def pose_burpee(self, p):
        # The feet take a little longer back and forth than in the plan below, or the hips would turn too fast.
        t = flow(p * self.BURPEE_ROUND, (0, .74, 1.40, 2.44, 3.12, self.BURPEE_ROUND), (0, .74, 1.12, 2.16, 2.54, self.BURPEE), {0: 1, 1: 1, 3: 1, 4: 1, 5: 1})
        z0, top = self.rig.data.bones['foot_l'].head_local.z, self._standing()
        (high, lt), (low, ll) = self.long_body
        off, on = 2.95, 3.29
        v = G * (on - off) / 2
        times = (0, .12, .70, .80, .96, 1.12, 1.20, 1.58, 1.66, 2.10, 2.20, 2.36, 2.52, off, on, 3.47, 3.58, 4.10, self.BURPEE)
        crouch = (.13, .43)
        ys = (0, 0, *(crouch[0],) * 2, .30, high.y, high.y, low.y, low.y, high.y, high.y, .30, crouch[0], -.02, -.02, .07, .07, 0, 0)
        zs = (top, top, *(crouch[1],) * 2, high.z + .10, high.z, high.z, low.z, low.z, high.z, high.z, high.z + .12, crouch[1] + .02, top + .060, top + .060, top - .17, top - .17, top, top)
        flying = off < t < on
        z = top + .060 + v * (t - off) - G * (t - off) ** 2 / 2 if flying else flow(t, times, zs, {13: v, 14: -v})
        lean = flow(t, times, (2, 2, 74, 74, 76, lt, lt, ll, ll, lt, lt, 78, 72, 2, 3, 26, 26, 2, 2))
        tip = flow(t, (0, .20, .66, .80, .92, 1.08, 2.20, 2.34, 2.50, 2.66, 2.80, off, 3.10, on, 3.40, self.BURPEE), (0, 0, 26, 30, 60, self.TIPTOE, self.TIPTOE, 60, 24, 0, 0, 46, 40, 32, 0, 0))
        back = flow(t, (0, .80, 1.10, 2.20, 2.50, self.BURPEE), (0, 0, 1, 1, 0, 0))
        lift = .07 * math.sin(math.pi * min(max((t - .80) / .30, 0), 1)) + .08 * math.sin(math.pi * min(max((t - 2.20) / .30, 0), 1))
        q = self._rolled(tip) + Vector((0, self.back_at * back, z0 + lift))
        if flying:
            q.z += z - top - .060
        self._whole((0, flow(t, times, ys), z), lean, {s: (q, tip, tip * (.4 if flying else 1)) for s in 'lr'}, flying=flying or lift > 0,
                    knees=(.14 - .04 * back, -1 + .75 * back, -.05 - .95 * back),
                    look=(-.10, -.12) if .7 < t < 2.5 else (-.2, -.24))
        w = flow(t, (0, .30, .70, 2.46, 2.84, self.BURPEE), (0, 0, 1, 1, 0, 0))              # how much of the hands is on the floor
        a = flow(t, (0, .12, .40, .66, 2.48, 2.62, 2.76, off, 3.12, 3.30, 3.60, 4.10, self.BURPEE), (5, 5, 34, 14, 14, 24, 50, 92, 132, 162, 100, 6, 5))
        bent = flow(t, (0, .12, .66, 2.50, off, 3.20, 3.47, 4.10, self.BURPEE), (14, 14, 10, 10, 26, 20, 36, 16, 14))
        self.shrug(back=-6 * w, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            up, fore = rad(a), rad(a + bent)
            sh, l0, l1 = self.head(f'upperarm_{s}'), self.pb(f'upperarm_{s}').bone.length, self.pb(f'lowerarm_{s}').bone.length
            d, e = Vector((sx * .18, -math.sin(up), -math.cos(up))).normalized(), Vector((sx * .04, -math.sin(fore), -math.cos(fore))).normalized()
            free = sh + (d * l0 + e * l1) * .997
            wrist = free.lerp(Vector((sx * self.hand.x, self.HANDS_AT, self.hand.z)), w)
            pole = Vector((sx * .35, math.cos(up), -math.sin(up))).lerp(Vector((sx * .80, .85, .25)), w)
            axis = self._thumb_side(sx, fore).lerp(X * -sx, w)
            forward = e.lerp(Vector((-sx * .10, -1, 0)), w)
            self._hand_at(s, wrist, axis, forward, pole, soft((w - .2) / .7))

    def _hand_at(self, s, wrist, axis, up, pole, flat=0):
        """Wrist here, thumb side along `axis`, knuckles along `up`. flat: 0 loose fingers, 1 stretched on the floor."""
        _, ax, kn = self.grip[s]
        self.fingers(s, {n: m.to_quaternion().slerp(Quaternion(), flat).to_matrix().to_4x4() for n, m in self.loose.items()})
        self.limb(f'upperarm_{s}', f'lowerarm_{s}', wrist, pole)
        ha = self.pb(f'hand_{s}')
        up = Vector(up).normalized()
        axis = (Vector(axis) - up * Vector(axis).dot(up)).normalized()
        m = (frame3(axis, up) @ frame3(ax, kn).transposed()).to_4x4()
        m.translation = ha.head
        ha.matrix = m
        update()
