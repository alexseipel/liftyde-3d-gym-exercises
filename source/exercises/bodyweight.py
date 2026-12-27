# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises on the floor, on a bar and on parallel bars."""
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from scene import DOWN_FIRST, flow, frame3, HOLD, MAT, positions, rad, soft, sphere, UP_FIRST, update, X, Y, Z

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
        beats=DOWN_FIRST, az=58, el=9, at=(0, -.1, .86), dist=8.6, lens=95),
    'bodylunge': dict(id='bodyweight-lunge', name='Lunge', equipment='Bodyweight', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, -.36, .84), dist=9.0, lens=95),
    'glutebridge': dict(id='glute-bridge', name='Glute bridge', equipment='Bodyweight', working=['glutes'], helping=['hamstrings'],
        beats=UP_FIRST, az=66, el=12, at=(0, .06, .24), dist=8.0, lens=95),
    'burpee': dict(id='burpee', name='Burpee', equipment='Bodyweight', working=['chest', 'quads'], helping=['triceps', 'front delts', 'glutes', 'abs', 'calves'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=64, el=8, at=(0, .18, 1.22), dist=15.4, lens=95, keys=49),
    'tridip': dict(id='triceps-dip', name='Triceps dip', equipment='Bodyweight', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=122, el=7, at=(0, .02, 1.12), dist=10.0, lens=95),
    'bodysplit': dict(id='bodyweight-bulgarian-split-squat', name='Bulgarian split squat', equipment='Bodyweight', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=62, el=8, at=(0, .22, .8), dist=8.8, lens=95),
    'neutralpullup': dict(id='neutral-grip-pull-up', name='Neutral-grip pull-up', equipment='Bodyweight', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=132, el=5, at=(0, -.02, 1.2), dist=11.4, lens=95),
    'weightedpullup': dict(id='weighted-pull-up', name='Weighted pull-up', equipment='Weight plate', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=134, el=5, at=(0, .05, 1.3), dist=11.4, lens=95),
    'weightedchinup': dict(id='weighted-chin-up', name='Weighted chin-up', equipment='Weight plate', working=['lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=128, el=5, at=(0, .05, 1.2), dist=11.4, lens=95),
    'weighteddip': dict(id='weighted-dip', name='Weighted dip', equipment='Weight plate', working=['chest'], helping=['triceps', 'front delts'],
        beats=DOWN_FIRST, az=44, el=6, at=(0, .02, 1.1), dist=10.4, lens=95),
    'weightedtridip': dict(id='weighted-triceps-dip', name='Weighted triceps dip', equipment='Weight plate', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=116, el=7, at=(0, .02, 1.1), dist=10.4, lens=95),
    'weightedpushup': dict(id='weighted-push-up', name='Weighted push-up', equipment='Weight plate', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=58, el=13, at=(0, -.7, .3), dist=9.0, lens=92),
    'weightedbackext': dict(id='weighted-back-extension', name='Weighted back extension', equipment='Weight plate', working=['lower back'], helping=['glutes', 'hamstrings'],
        beats=DOWN_FIRST, az=118, el=10, at=(0, .12, .84), dist=9.4, lens=92),
    'platefrontraise': dict(id='plate-front-raise', name='Front raise', equipment='Weight plate', working=['front delts'], helping=[],
        beats=UP_FIRST, az=34, el=22, at=(0, -.1, .93), dist=9.4, lens=90),
    'platepinch': dict(id='plate-pinch', name='Plate pinch', equipment='Weight plate', working=['forearms'], helping=[],
        beats=HOLD, az=34, el=7, at=(0, 0, .9), dist=9.0, lens=90),
    'bodycalf': dict(id='bodyweight-calf-raise', name='Calf raise', equipment='Bodyweight', working=['calves'], helping=[],
        beats=UP_FIRST, az=136, el=8, at=(0, -.1, .92), dist=10.0, lens=92),
    'negpullup': dict(id='negative-pull-up', name='Negative pull-up', equipment='Bodyweight', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=[(3.9, 1), (.5, 1), (1.0, 0), (.5, 0)], az=146, el=6, at=(0, .05, 1.4), dist=12.6, lens=95, keys=49),
    'negchinup': dict(id='negative-chin-up', name='Negative chin-up', equipment='Bodyweight', working=['lats'], helping=['biceps', 'upper back'],
        beats=[(3.9, 1), (.5, 1), (1.0, 0), (.5, 0)], az=146, el=6, at=(0, .05, 1.26), dist=12.6, lens=95, keys=49),
    'negdip': dict(id='negative-dip', name='Negative dip', equipment='Bodyweight', working=['chest'], helping=['triceps', 'front delts'],
        beats=[(3.9, 1), (.5, 1), (1.0, 0), (.5, 0)], az=48, el=7, at=(0, .04, 1.14), dist=11.8, lens=95, keys=49),
    'muscleup': dict(id='muscle-up', name='Muscle-up', equipment='Bodyweight', working=['lats', 'chest', 'triceps'], helping=['upper back', 'biceps', 'front delts'],
        beats=[(2.4, 1), (.3, 1), (2.6, 0), (.4, 0)], az=62, el=6, at=(0, .05, 1.36), dist=13.2, lens=95, keys=25),
    'deadhang': dict(id='dead-hang', name='Dead hang', equipment='Bodyweight', working=['forearms', 'lats'], helping=['upper back'],
        beats=HOLD, az=146, el=5, at=(0, .05, 1.22), dist=11.4, lens=95),
    'jumpsquat': dict(id='jump-squat', name='Jump squat', equipment='Bodyweight', working=['quads', 'glutes'], helping=['calves', 'hamstrings'],
        beats=[(.95, 1), (.1, 1), (.9, 0), (1.15, 0)], az=54, el=7, at=(0, -.02, 1.0), dist=11.0, lens=90, keys=49),
    'pistol': dict(id='pistol-squat', name='Pistol squat', equipment='Bodyweight', working=['quads', 'glutes'], helping=['inner thighs', 'abs'],
        beats=DOWN_FIRST, az=66, el=8, at=(0, -.22, .88), dist=9.8, lens=90),
    'wallsit': dict(id='wall-sit', name='Wall sit', equipment='Bodyweight', working=['quads'], helping=['glutes'],
        beats=HOLD, az=56, el=10, at=(0, .16, .72), dist=9.2, lens=90),
    'sissy': dict(id='sissy-squat', name='Sissy squat', equipment='Bodyweight', working=['quads'], helping=[],
        beats=DOWN_FIRST, az=62, el=8, at=(0, .08, .92), dist=10.2, lens=90),
    'onelegbridge': dict(id='single-leg-glute-bridge', name='Single-leg glute bridge', equipment='Bodyweight', working=['glutes'], helping=['hamstrings'],
        beats=UP_FIRST, az=66, el=12, at=(0, .02, .34), dist=8.6, lens=95),
    'nordic': dict(id='nordic-hamstring-curl', name='Nordic hamstring curl', equipment='Bodyweight', working=['hamstrings'], helping=['glutes', 'lower back'],
        beats=[(3.4, 1), (.4, 1), (1.7, 0), (.48, 0)], az=104, el=11, at=(0, -.1, .58), dist=9.6, lens=95),
    'ballcurl': dict(id='stability-ball-leg-curl', name='Leg curl', equipment='Stability ball', working=['hamstrings'], helping=['glutes', 'calves'],
        beats=UP_FIRST, az=70, el=12, at=(0, -.16, .36), dist=9.8, lens=95),
    'superman': dict(id='superman', name='Superman', equipment='Bodyweight', working=['lower back', 'glutes'], helping=['hamstrings', 'rear delts', 'upper back'],
        beats=[(1.3, 1), (1.2, 1), (1.5, 0), (.5, 0)], az=118, el=20, at=(0, -.06, .16), dist=11.6, lens=95),
    'pikepushup': dict(id='pike-push-up', name='Pike push-up', equipment='Bodyweight', working=['front delts', 'side delts'], helping=['triceps', 'upper back'],
        beats=DOWN_FIRST, az=46, el=11, at=(0, .56, .44), dist=9.6, lens=95),
    'handstandpushup': dict(id='handstand-push-up', name='Handstand push-up', equipment='Bodyweight', working=['front delts', 'side delts'], helping=['triceps', 'upper back'],
        beats=DOWN_FIRST, az=130, el=7, at=(0, -.06, .98), dist=12.2, lens=95),
    'boxjump': dict(id='box-jump', name='Box jump', equipment='Box', working=['quads', 'glutes'], helping=['calves', 'hamstrings'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=62, el=8, at=(0, -.28, 1.19), dist=15.0, lens=95, keys=49),
    'sledpush': dict(id='sled-push', name='Sled push', equipment='Sled', working=['quads', 'glutes'], helping=['calves', 'hamstrings', 'front delts', 'triceps'],
        beats=[(1.1, 1), (0, 1), (1.1, 0), (0, 0)], az=72, el=10, at=(0, -.6, .72), dist=12.8, lens=95, keys=49),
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

    PULL_CROSS = .48                # the rail on the floor, behind the body

    def build_pullup(self):
        z = self.BAR_HIGH
        self.rod('Pull-up bar', (-.66, 0, z), (.66, 0, z), .0155, 'steel')
        for sx in (-1, 1):
            self.box(f'Upright {sx}', (.06, .07, z + .06), (sx * .66, .0, (z + .06) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.08, 1.10, .05), (sx * .66, .0, .025), 'frame', bevel=.01)
            self.rod(f'Grip {sx}', (sx * self.PULL_SLEEVE[0], 0, z), (sx * self.PULL_SLEEVE[1], 0, z), .0175, 'rubber', bevel=.002)
            self.box(f'End {sx}', (.012, .075, .045), (sx * .696, 0, z), 'accent', bevel=.004)
        self.box('Cross', (1.26, .06, .05), (0, self.PULL_CROSS, .03), 'frame', bevel=.01)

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

    # --- used by several of the following --------------------------------------------------------------

    def _put_step(self, x, y, top, wide=.52, deep=.40):
        self.step_at = Vector((x, y, top))
        self.box('Step', (wide, deep, top), (0, y - .06, top / 2), 'frame', bevel=.014)
        self.box('Step top', (wide - .03, deep - .03, .008), (0, y - .06, top + .002), 'rubber', bevel=.002)

    # Negatives: four seconds down, the feet land on the box when the arms are at their end, then one push of the legs and the
    # arms bring the body up again. In seconds: down, rest on the box, push until the toes leave it; the rest of the way up
    # follows from the speed they give, and what is left of ROUND is rest at the top.
    ROUND, DOWN, REST, PUSH = 5.9, 3.9, .50, .44

    def _put_box(self, pose, x, y, z, **box):
        """The box goes where the feet hang when the arms are at their end. y, z: from the hip to the ankle on the way down."""
        ankle = self.rig.data.bones['foot_l'].head_local.z
        top, low = [(pose(p), self.head('thigh_l'))[1] for p in (0, 1)]
        self.tucked, self.landed = Vector((0, y, z)), low + Vector((0, y, z))
        self.landed.x = x
        self.whole_way = top.z - low.z
        self.long = (self.rig.data.bones['thigh_l'].length + self.rig.data.bones['calf_l'].length) * .985
        self.off = min(math.sqrt(self.long ** 2 - y ** 2) + z + .085, self.whole_way * .7)     # how far up the toes leave the box
        self._put_step(x, self.landed.y - .02, self.landed.z - ankle - .006, **box)

    def _down_slowly(self, w):
        """How far down the body is (1: arms at their end), and how long ago the toes have left the box (s)."""
        s = w * self.ROUND
        if s < self.DOWN:                                              # even speed, soft at both ends
            x, r = s / self.DOWN, .12
            return (x * x / 2 / r if x < r else 1 - r - (1 - x) ** 2 / 2 / r if x > 1 - r else x - r / 2) / (1 - r), 9
        s -= self.DOWN + self.REST
        fast = 2 * self.off / self.PUSH                                # m/s when the toes leave the box
        slow = 2 * (self.whole_way - self.off) / fast                  # s until the top, the arms pull all the way
        if s < self.PUSH:
            h = self.off * (max(s, 0) / self.PUSH) ** 2
        else:
            h = self.off + (self.whole_way - self.off) * (1 - max(1 - (s - self.PUSH) / slow, 0) ** 2)
        return 1 - h / self.whole_way, s - self.PUSH

    def _feet_down(self, w, gone, tip):
        """The knees stay bent on the way down, so that the feet come onto the box from above."""
        s = w * self.ROUND
        up = s > self.DOWN and gone < 0
        clear = Vector((0, 0, .10 * (soft((self.DOWN - s) / .9) if s < self.DOWN else 1)))      # the arms carry until the end
        for side, sx in (('l', 1), ('r', -1)):
            hip = self.head('thigh_' + side)
            at, bend = hip + self.tucked + clear, tip
            at.x = sx * self.landed.x
            if up:                                                     # flat, then onto the toes
                at = Vector((at.x, self.landed.y, self.landed.z))
                gap = max((hip - at).length - self.long, 0)
                bend = math.degrees(math.asin(min(gap / .125, .75)))
                at += Vector((0, -.125 * (1 - math.cos(rad(bend))), gap))
            elif gone < .7:                                            # long for a moment, then the knees bend again
                q = soft(gone / .62)
                long = hip + Vector((0, .05, -self.long + .004))
                long.x = at.x
                at, bend = long.lerp(at, q), 43 + (tip - 43) * q
            elif gone == 9:                                            # flat when they land
                bend = tip * soft((self.DOWN - s) / 1.1)
            self.leg(side, at, Vector((sx * .12, -1, -.1)), bend)

    BELT_Z, CHAIN = .075, .50       # the belt's middle above the hip joints, length of the chain on each side
    PLATE = .150

    def _belt(self):
        """The belt and a plate on its chain."""
        self._belt_ring()
        plate = self.empty('plate')
        self.rubber_disc('Plate', -.023, .023, self.PLATE, plate)
        self.cables = []
        self.chains = [self.thread(f'Chain {sx}', .0058, 'steel') for sx in (-1, 1)]
        self.plate_off = 0
        for p in (0, .5, 1):                                        # it hangs in front of the thighs, not in them
            self.pose(p)
            hip, body = self.hip_now(), self.torso()
            body = body[abs(body[:, 0]) < .034]
            while True:
                c = self._plate_at()
                if np.hypot(body[:, 1] - c.y, body[:, 2] - c.z).min() > self.PLATE + .006 or c.y < hip.y - .30:
                    break
                self.plate_off -= .005

    def hip_now(self):
        return (self.head('thigh_l') + self.head('thigh_r')) / 2

    def _plate_at(self):
        belt = self.on_chest('pelvis')
        a, b = (belt @ v for v in self.rings)
        mid = (a + b) / 2
        off = self.plate_off
        return Vector((0, mid.y + off, mid.z - math.sqrt(self.CHAIN ** 2 - off ** 2 - ((a - b).length / 2 - .025) ** 2)))

    def _hang_plate(self):
        if 'belt' not in self.moving:
            return
        belt = self.on_chest('pelvis')
        self.moving['belt'].matrix_world = belt
        c = self._plate_at()
        self.moving['plate'].matrix_world = Matrix.Translation(c)
        for chain, ring, sx in zip(self.chains, self.rings, (-1, 1)):
            self.stretch(chain, belt @ ring, c + X * sx * .025)

    def pose_tridip(self, p):
        self._dip(p, 5 + 7 * p, .05)

    # --- triceps dip -----------------------------------------------------------------------------------

    def build_tridip(self):
        self.build_dip()

    # --- bulgarian split squat -------------------------------------------------------------------------

    def build_bodysplit(self):
        self._bench_behind()

    def pose_bodysplit(self, p):
        self._split_body(p)
        self._hands_on_hips()

    # --- neutral-grip pull-up --------------------------------------------------------------------------

    def build_neutralpullup(self):
        self.PULL_GRIP, self.PULL_BEHIND, self.BAR_HIGH = .235, .045, 2.18
        self.PULL_FEET = .30, -.74
        z, y = self.BAR_HIGH, -.40                                  # the bar that carries the handles is in front of the face
        self.rod('Pull-up bar', (-.66, y, z), (.66, y, z), .0190, 'steel')
        for sx in (-1, 1):
            x = sx * self.PULL_GRIP
            self.rod(f'Handle {sx}', (x, y, z), (x, .115, z), .0155, 'steel')
            self.rod(f'Handle grip {sx}', (x, -.080, z), (x, .100, z), .0175, 'rubber', bevel=.002)
            self.rod(f'Handle tip {sx}', (x, .105, z), (x, .121, z), .0200, 'accent', bevel=.003)
            self.box(f'Upright {sx}', (.06, .07, z + .06), (sx * .66, y, (z + .06) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.08, 1.20, .05), (sx * .66, y + .20, .025), 'frame', bevel=.01)
        self.box('Cross', (1.26, .06, .05), (0, y - .28, .03), 'frame', bevel=.01)

    def pose_neutralpullup(self, p):
        self._pull_body(p)
        for s, sx in (('l', 1), ('r', -1)):                         # palms face each other, elbows come down in front
            pole = Vector((sx * (.50 - .20 * p), -.80 + .30 * p, -.35 - .65 * p))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), Y, Vector((-sx * .02, 0, 1)), pole, .8)

    # --- weighted pull-up ------------------------------------------------------------------------------

    def build_weightedpullup(self):
        self.build_pullup()
        self._belt()

    def pose_weightedpullup(self, p):
        self.pose_pullup(p)
        self._hang_plate()

    # --- weighted chin-up ------------------------------------------------------------------------------

    def build_weightedchinup(self):
        self.build_chinup()
        self._belt()

    def pose_weightedchinup(self, p):
        self.pose_chinup(p)
        self._hang_plate()

    # --- weighted dip ----------------------------------------------------------------------------------

    def build_weighteddip(self):
        self.build_dip()
        self._belt()

    def pose_weighteddip(self, p):
        self.pose_dip(p)
        self._hang_plate()

    # --- weighted triceps dip --------------------------------------------------------------------------

    def build_weightedtridip(self):
        self.build_dip()
        self._belt()

    def pose_weightedtridip(self, p):
        self.pose_tridip(p)
        self._hang_plate()

    # --- weighted push-up ------------------------------------------------------------------------------

    def build_weightedpushup(self):
        co = np.array([v.co for v in self.body.data.vertices])
        z, r = 1.33, .165
        near = co[(np.hypot(co[:, 0], co[:, 2] - z) < r) & (abs(co[:, 0]) < .15)]
        self.plate_at = Vector((0, float(near[:, 1].max()) + .026, z))
        self.rubber_disc('Plate', -.026, .026, r, self.empty('plate'))
        self.build_pushup()

    def pose_weightedpushup(self, p):
        self.pose_pushup(p)
        self._plate_on_chest()                                      # it rides on the back in the same way

    # --- weighted back extension -----------------------------------------------------------------------

    def build_weightedbackext(self):
        self.HYPER_GRIPS = False                                    # the arms with the plate need their place
        self.build_backext()
        self._chest_plate(1.325, .126)

    def pose_weightedbackext(self, p):
        self._hyper_body(p)
        self._plate_on_chest()
        self._hands_on_plate()

    # --- front raise -----------------------------------------------------------------------------------

    def build_platefrontraise(self):
        self.rubber_disc('Plate', -.024, .024, .175, self.empty('plate'))

    def pose_platefrontraise(self, p):
        self._stand(-2)
        self.shrug(up=12 * soft(p * 1.1 - .1), back=3)
        a = rad(23 + 72 * p)                                        # up to the height of the eyes
        way = Vector((0, -math.sin(a), -math.cos(a)))
        b = a + rad(4 + 30 * p)                                     # the plate tips up, so that its face looks forward
        u = Vector((0, -math.sin(b), -math.cos(b)))
        sh, r = self.head('upperarm_l'), .175
        far = (self.pb('upperarm_l').bone.length + self.pb('lowerarm_l').bone.length) * .965
        wrist = sh + way * math.sqrt(far ** 2 - (sh.x - r - .022) ** 2)
        c = Vector((0, wrist.y, wrist.z)) + u * .070
        for s, sx in (('l', 1), ('r', -1)):
            self.cup(s, c + X * sx * (r + .002), X * -sx, u, Vector((sx * .40, math.cos(a), -math.sin(a))), self.loose)      # elbows back, then down: the front of the shoulder stays in front
        n = Vector((0, u.z, -u.y))
        m = Matrix((n, u.cross(n), u)).transposed().to_4x4()
        m.translation = c
        self.moving['plate'].matrix_world = m

    # --- plate pinch -----------------------------------------------------------------------------------

    PINCH = .034                    # two small plates, smooth sides out

    def build_platepinch(self):
        root = self.empty('bell_l')
        for i, a in enumerate((-.5, 0)):
            self.rubber_disc(f'Plate {i}', self.PINCH * a, self.PINCH * (a + .48), .125, root)

    def pose_platepinch(self, p):
        self._stand(0)
        self.shrug(up=-1 + .5 * p)
        self._arm_out('r')
        sh = self.head('upperarm_l')
        far = (self.pb('upperarm_l').bone.length + self.pb('lowerarm_l').bone.length) * .994 + .070
        at = sh + Vector((.17, -.05, -1)).normalized() * far
        at.x += .022
        down = Vector((.03, -.04, -1)).normalized()
        self.cup('l', at, -X, down, Vector((.4, 1, 0)))
        mid = at + down * .055
        centre = Vector((at.x - self.PINCH / 2 + .008, mid.y, mid.z - .125 + .012))
        inner = centre.x - self.PINCH / 2 - .011                    # the thumb reaches over the rim
        for i, (dy, dz) in ((1, (-.034, .030)), (2, (-.030, .000)), (3, (-.020, -.028))):
            b = self.pb(f'thumb_0{i}_l')
            x = {1: centre.x - .004, 2: inner, 3: inner}[i]
            goal = Vector((x, mid.y + dy, centre.z + .125 + dz))
            r = (b.tail - b.head).rotation_difference(goal - b.head)
            self.turn(b.name, r.axis, math.degrees(r.angle))
        self.moving['bell_l'].matrix_world = Matrix.Translation(centre)

    # --- calf raise ------------------------------------------------------------------------------------

    def pose_bodycalf(self, p):
        self._calf_body(-15 + 54 * p)
        for s, sx in (('l', 1), ('r', -1)):                         # both hands on the rail, only for balance
            self.hold(s, Vector((sx * self.rail.x, *self.rail.yz)), X * -sx, Vector((0, -1, .1)), Vector((sx * .45, .30, -1)), .85)

    # --- negative pull-up ------------------------------------------------------------------------------

    def build_negpullup(self):
        self.build_pullup()
        self._put_box(lambda low: self.pose_pullup(1 - low), .105, .05, -.70)

    def pose_negpullup(self, w):
        low, gone = self._down_slowly(w)
        self.pose_pullup(1 - low)
        self._feet_down(w, gone, 22)

    # --- negative chin-up ------------------------------------------------------------------------------

    def build_negchinup(self):
        self.build_chinup()
        self._put_box(lambda low: self.pose_chinup(1 - low), .105, .05, -.70)

    def pose_negchinup(self, w):
        low, gone = self._down_slowly(w)
        self.pose_chinup(1 - low)
        self._feet_down(w, gone, 22)

    # --- negative dip ----------------------------------------------------------------------------------

    def build_negdip(self):
        self.build_dip()
        self._put_box(self.pose_dip, .105, .10, -.72, wide=.40, deep=.42)

    def pose_negdip(self, w):
        low, gone = self._down_slowly(w)
        self.pose_dip(low)
        self._feet_down(w, gone, 26)

    # --- muscle-up -------------------------------------------------------------------------------------

    #         p   shoulder over the bar, how far the trunk leans, how far the hand has turned over the bar, elbow: out, back, up; how far the hips bend
    RISE = ((.00, None, -3, 0, (.80, -.30, -.55), 4),
            (.22, -.300, -12, 14, (.62, .00, -.80), 16),
            (.42, .000, -14, 40, (.40, .55, -.75), 26),
            (.56, .135, 6, 74, (.36, 1, -.05), 26),
            (.68, .215, 27, 96, (.32, 1, .35), 20),
            (1.0, .500, 8, 112, (.30, 1, .10), 4))

    def _rise(self, p):
        """The row of RISE at p, softly between its lines."""
        k = np.array([r[0] for r in self.RISE])
        rows = np.array([[r[1], r[2], r[3], *r[4], r[5]] for r in self.rise_rows], float)
        slope = np.gradient(rows, k, axis=0)
        slope[0] = slope[-1] = 0
        i = min(int(np.searchsorted(k, p, 'right')) - 1, len(k) - 2)
        h = k[i + 1] - k[i]
        t = (p - k[i]) / h
        return ((1 + 2 * t) * (1 - t) ** 2 * rows[i] + t * (1 - t) ** 2 * h * slope[i] + t * t * (3 - 2 * t) * rows[i + 1] + t * t * (t - 1) * h * slope[i + 1])

    def _rise_body(self, p, y):
        up, lean, _, _, _, _, bent = self._rise(p)
        goal = Vector((0, y, self.BAR_HIGH + up))

        def body(hip):
            self.reset()
            self.trunk(hip, lean)
            self.turn('neck_01', X, -.20 * lean)
            self.turn('head', X, -.25 * lean)
            self.shrug(up=20 * max(1 - p * 2.4, 0) ** 1.2, back=10 * math.sin(math.pi * min(p * 1.4, 1)), lean=lean)
        self.shoulders_to(goal, body)
        for s, sx in (('l', 1), ('r', -1)):
            hip = self.head('thigh_' + s)
            a = rad(bent - lean)
            self.leg(s, hip + Vector((sx * .008, .28 - .52 * math.sin(a), -.52 * math.cos(a))), Vector((sx * .05, -1, -.1)), 52)

    def build_muscleup(self):
        self.PULL_GRIP, self.PULL_SLEEVE, self.BAR_HIGH = .270, (.16, .38), 1.95      # so low that the knees stay bent
        self.build_pullup()
        r = self.reach('l', .997)
        side = self.PULL_GRIP - self.rig.data.bones['upperarm_l'].head_local.x
        rows = [list(q) for q in self.RISE]
        rows[0][1] = -math.sqrt(r * r - side ** 2 - .03 ** 2)
        c, ax, kn = self.grip['l']
        q, b = rad(rows[-1][3]), self.rig.data.bones
        wrist = -((frame3(-X, Vector((0, -math.sin(q), math.cos(q)))) @ frame3(ax, kn).transposed()) @ c)
        arm = (b['upperarm_l'].length + b['lowerarm_l'].length) * .990
        self.rise_rows = rows
        self.rise_y = []
        for i in range(25):                                         # as close to the bar as the body allows
            p = i / 24
            y = .03 + .10 * soft(p / .3) if p < .6 else -.06
            for _ in range(3):
                self._rise_body(p, y)
                co = self.torso()
                near = co[(abs(co[:, 0]) < .30) & (abs(co[:, 2] - self.BAR_HIGH) < .045)]
                room = float(near[:, 1].min()) - .0142 - .012 if len(near) else 1
                if room < 0 or (p > .4 and room > .02):
                    y -= room - .004
            self.rise_y.append(y)
        y = np.array(self.rise_y)
        for _ in range(2):                                          # evenly, and never closer than that
            y = np.maximum(y, np.convolve(np.r_[y[0], y, y[-1]], (.25, .5, .25), 'valid'))
        self.rise_y = y
        for _ in range(4):                                          # and up there on straight arms
            self._rise_body(1, y[-1])
            sh = self.head('upperarm_l')
            w = Vector((self.PULL_GRIP, 0, self.BAR_HIGH)) + wrist
            rows[-1][1] += w.z + math.sqrt(arm ** 2 - (sh.x - w.x) ** 2 - (sh.y - w.y) ** 2) - sh.z

    def pose_muscleup(self, p):
        self._rise_body(p, float(np.interp(p, np.linspace(0, 1, 25), self.rise_y)))
        _, _, over, *pole, _ = self._rise(p)
        q = rad(over)
        for s, sx in (('l', 1), ('r', -1)):
            up = Vector((0, -math.sin(q), math.cos(q)))
            self.hold(s, Vector((sx * self.PULL_GRIP, 0, self.BAR_HIGH)), X * -sx, up, Vector((sx * pole[0], pole[1], pole[2])))

    # --- dead hang -------------------------------------------------------------------------------------

    def build_deadhang(self):
        self.PULL_GRIP, self.PULL_SLEEVE = .245, (.13, .36)
        self.build_pullup()

    def pose_deadhang(self, p):
        self.pose_pullup(0)
        for s, sx in (('l', 1), ('r', -1)):
            hip = self.head('thigh_' + s)
            self.leg(s, hip + Vector((sx * .010, .030, -.835)), Vector((sx * .05, -1, 0)), 38)

    # --- jump squat ------------------------------------------------------------------------------------

    JUMP_LOW, JUMP_LAND, G = .30, .21, 9.81

    def _jump_way(self, t):
        """How high the hips are above standing, how far the heels are lifted, and whether the feet are in the air."""
        up, v = self.jump_up, self.G * .36 / 2
        ease = lambda x: (1 - math.cos(math.pi * min(1, max(0, x)))) / 2

        def curve(x, d, a, va, b, vb):                              # from a to b in d seconds, with these speeds at the ends
            return a * (1 + 2 * x) * (1 - x) ** 2 + va * d * x * (1 - x) ** 2 + b * x * x * (3 - 2 * x) + vb * d * x * x * (x - 1)
        if t < 1.05:
            return -self.JUMP_LOW * ease(t / .95), 0, False
        if t < 1.49:
            return curve((t - 1.05) / .44, .44, -self.JUMP_LOW, 0, up, v), 46 * soft((t - 1.27) / .24), False
        if t < 1.85:
            a = t - 1.49
            return up + v * a - self.G * a * a / 2, 46, True
        if t < 2.21:
            return curve((t - 1.85) / .36, .36, up, -v, -self.JUMP_LAND, 0), 46 * (1 - soft((t - 1.84) / .17)), False
        return -self.JUMP_LAND * (1 - ease((t - 2.21) / .55)), 0, False

    def build_jumpsquat(self):
        self.box('Mat', (.92, .92, .004), (0, -.06, .002), 'frame', bevel=.0015)
        self.UPRIGHT, self.bar_rest = (4, -1), Vector((0, -.030, 1.36))
        self.jump_z = []
        for i in range(41):
            self._squat_body(i / 40)
            self.jump_z.append(self.head('thigh_l').z)
        self.jump_up = (self.over_ball(46) - self.over_ball(0)).z

    ARMS = ((0, 6, 20), (.95, -34, 34), (1.05, -34, 36), (1.50, 44, 48), (1.72, 40, 46), (2.21, 6, 34), (2.75, 6, 20), (9, 6, 20))

    def pose_jumpsquat(self, p):
        t = p * 3.10
        high, tip, air = self._jump_way(t)
        way = self.over_ball(tip) - self.over_ball(0)
        z = np.array(self.jump_z)
        if air:                                                     # long legs, ready to give when they land
            bend = .012 + .03 * soft((t - 1.60) / .25)
        else:
            bend = float(np.interp(-(z[0] + high - way.z), -z, np.linspace(0, 1, 41)))
        self._squat_body(bend)
        hip = (self.head('thigh_l') + self.head('thigh_r')) / 2
        up = z[0] + high - hip.z if air else way.z
        shift = Vector((0, way.y, up))
        self.trunk(hip + shift, self.lean)
        self.turn('neck_01', X, -.22 * self.lean)
        self.turn('head', X, -.28 * self.lean)
        for s, sx in (('l', 1), ('r', -1)):
            ankle = Vector((sx * self.STANCE, 0, self.rig.data.bones['foot_l'].head_local.z)) + shift
            self.leg(s, ankle, Vector((sx * math.sin(rad(self.TOE)), -math.cos(rad(self.TOE)), 0)), tip, self.TOE)
            self.bend_toes(s, -tip * (1 - .7 * math.sin(math.pi * min(1, max(0, (t - 1.49) / .36)))))
        i = max(k for k, row in enumerate(self.ARMS) if row[0] <= t + 1e-9)
        a, b = self.ARMS[i], self.ARMS[min(i + 1, len(self.ARMS) - 1)]
        k = soft((t - a[0]) / max(b[0] - a[0], 1e-6))
        swing, bent = rad(a[1] + (b[1] - a[1]) * k), rad(a[2] + (b[2] - a[2]) * k)
        wide = .28 + .17 * math.sin(math.pi * min(1, max(0, (t - .40) / 1.10)))     # round the outside of the knees
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * wide, -math.sin(swing), -math.cos(swing))), Vector((sx * (wide - .14), -math.sin(swing + bent), -math.cos(swing + bent))),
                     Vector((-sx * .4, -1, 0)), False)
            self.fingers(s, self.loose)

    # --- pistol squat ----------------------------------------------------------------------------------

    def build_pistol(self):
        self.box('Mat', (.80, 1.30, .004), (0, -.36, .002), 'frame', bevel=.0015)

    def pose_pistol(self, p):
        """On the left leg. The other one stays straight and rises in front, the arms keep the balance."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z + .004
        shin, thigh, x = rad(3 + 33 * p ** .85), rad(1 + 114 * p), .045
        y, z = -a * math.sin(shin) + c * math.sin(thigh), a * math.cos(shin) + c * math.cos(thigh)
        hip = Vector((0, y, z0 + min(z, math.sqrt(((a + c) * .9965) ** 2 - y * y - (b['thigh_l'].head_local.x - x) ** 2))))
        lean = 3 + 41 * p
        self.trunk(hip, lean)
        self.turn('spine_01', X, 5 * p)
        self.turn('neck_01', X, -.24 * lean)
        self.turn('head', X, -.28 * lean)
        self.leg('l', Vector((x, 0, z0)), Vector((.06, -1, 0)), 0, 5)
        up = rad(20 + 66 * math.sin(p * math.pi / 2))
        self.leg('r', self.head('thigh_r') + Vector((.02, -math.sin(up), -math.cos(up))) * (a + c) * .985, Vector((0, -math.cos(up), math.sin(up))), -math.degrees(up) + 12, 3)
        self.shrug(back=-8, lean=lean)
        long = (b['upperarm_l'].length + b['lowerarm_l'].length) * .985
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((-sx * .03, -1, -.04)).normalized()
            self.plant(s, self.head(f'upperarm_{s}') + d * long, d, Vector((sx * .8, 0, -.6)))

    # --- wall sit --------------------------------------------------------------------------------------

    def build_wallsit(self):
        self._sit_at_wall()
        co = self.torso()
        back = float(co[co[:, 2] > self.head('thigh_l').z + .05, 1].max())
        self.box('Wall', (1.15, .05, 1.52), (0, back + .025 - .004, .76), 'frame', bevel=.006)

    def _sit_at_wall(self):
        self.reset()
        self.trunk(self.legs(0, 90, .150, 8), -2)
        self.feet((.150, 0), 8)
        self.shrug(back=6)

    def pose_wallsit(self, p):
        self._sit_at_wall()
        for s, sx in (('l', 1), ('r', -1)):
            self.arm(s, Vector((sx * .30, .06, -1)), Vector((sx * .10, .02, -1)), Vector((-sx * .3, -1, 0)), False)
            self.fingers(s, self.loose)

    # --- sissy squat -----------------------------------------------------------------------------------

    def build_sissy(self):
        self.post = Vector((-.40, -.20, 1.05))
        x, y, _ = self.post
        self.rod('Post', (x, y, .03), (x, y, 1.42), .024, 'frame', bevel=.004)
        self.ball('Post end', (x, y, 1.42), .0245, 'frame')
        self.box('Post foot', (.30, .30, .036), (x - .06, y, .018), 'frame', bevel=.010)

    def pose_sissy(self, p):
        """From the knees to the shoulders one straight line. One hand holds on."""
        self.reset()
        b = self.rig.data.bones
        tip = 26 + 26 * p
        ankle = self.over_ball(tip)
        shin, back = rad(4 + 57 * p), rad(2 + 45 * p)
        hip = ankle + Vector((0, -math.sin(shin), math.cos(shin))) * b['calf_l'].length + Vector((0, math.sin(back), math.cos(back))) * b['thigh_l'].length * .998
        self.trunk(hip, -math.degrees(back))
        self.turn('neck_01', X, .22 * math.degrees(back))
        self.turn('head', X, .30 * math.degrees(back))
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .110, Vector((sx * .05, -1, .2)), tip, 4)
            self.bend_toes(s, -tip)
        self.hold('r', self.post, Z, Vector((-.30, -1, 0)), Vector((-.6, .5, -1)), .4)
        self._hands_on_hips('l')

    # --- single-leg glute bridge -----------------------------------------------------------------------

    def build_onelegbridge(self):
        self.build_glutebridge()

    def pose_onelegbridge(self, p):
        """Only the left foot pushes. The other thigh stays beside the working one, that leg is stretched."""
        self._bridge_body(p, float(np.interp(p, np.linspace(0, 1, 7), self.nods)))
        b = self.rig.data.bones
        z = b['foot_l'].head_local.z + MAT
        self.leg('l', Vector((.085, self.heels, z)), Vector((.05, -.4, 1)), 0, 4)
        way = (self.head('calf_l') - self.head('thigh_l')).normalized()
        way.x = 0
        q = math.degrees(math.atan2(way.y, -way.z))
        self.leg('r', self.head('thigh_r') + way.normalized() * (b['thigh_l'].length + b['calf_l'].length) * .990, Vector((0, way.z, -way.y)), q + 14, 3)
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .315, sh.y - .520, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- nordic hamstring curl -------------------------------------------------------------------------

    NORDIC = (3, 74)

    def build_nordic(self):
        self.nordic_knee = Vector((0, .10, .135))
        self._knee_fall(self.NORDIC[0], self.nordic_knee)
        y = self.head('foot_l').y
        self.box('Base', (.52, .92, .030), (0, .32, .015), 'frame', bevel=.008)
        self.box('Knee pad', (.46, .30, .050), (0, .085, .055), 'pad', bevel=.020)
        co = self.torso()
        on = abs(co[:, 1] - (y - .055)) < .03
        self.hook_z = float(co[on & (co[:, 2] < .30), 2].max()) + .044
        self.rod('Roller', (-.215, y - .055, self.hook_z), (.215, y - .055, self.hook_z), .048, 'pad', bevel=.016)
        self.rod('Roller axle', (-.240, y - .055, self.hook_z), (.240, y - .055, self.hook_z), .013, 'steel')
        for sx in (-1, 1):
            self.box(f'Roller post {sx}', (.035, .060, self.hook_z), (sx * .238, y - .055, self.hook_z / 2 + .015), 'frame', bevel=.008)
        self.box('Mat', (.72, .86, MAT), (0, -.62, MAT / 2), 'frame', bevel=.004)
        # The hands stay in front of the chest, so far that they just meet the mat at the end.
        self._knee_fall(self.NORDIC[1], self.nordic_knee)
        self.shrug(back=-6, lean=self.NORDIC[1])
        r = Matrix.Rotation(rad(self.NORDIC[1]), 3, 'X')
        sh = self.head('upperarm_l')
        n = r @ -Y
        self.catch = (sh.z - MAT - .004) / -n.z                     # along the way the chest faces

    def pose_nordic(self, p):
        lean = self.NORDIC[0] + (self.NORDIC[1] - self.NORDIC[0]) * p
        self._knee_fall(lean, self.nordic_knee)
        self.shrug(back=-6, lean=lean)
        r = Matrix.Rotation(rad(lean), 3, 'X')
        far = .20 + (self.catch - .20) * soft((p - .35) / .60)
        tip = r @ Matrix.Rotation(rad((90 - self.NORDIC[1]) * soft((p - .5) / .5)), 3, 'X')
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            at = sh + r @ Vector((sx * .045, -far, -.045))
            if p == 1:
                at.z = MAT + .002
            self.cup(s, at, tip @ -Y, tip @ Vector((-sx * .12, 0, 1)), r @ Vector((sx * .75, .10, -1)), None)

    # --- leg curl --------------------------------------------------------------------------------------

    BALL, HEEL, BALL_ROLL = .290, .074, (-20, 30)      # radius of the ball, from ankle to ball, where the heels lie on it (degrees from its top)

    def _ball_body(self, p):
        """Shoulders and arms on the mat, heels on the ball. Returns where the ball is now."""
        t = rad(self.BALL_ROLL[0] + (self.BALL_ROLL[1] - self.BALL_ROLL[0]) * p)
        self._bridge_body(1 + .12 * soft(p), self.ball_nod)
        ball = Vector((0, self.ball_y + self.BALL * (t - rad(self.BALL_ROLL[0])), self.BALL + MAT))
        ankle = ball + Vector((0, math.sin(t), math.cos(t))) * (self.BALL + self.HEEL)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .095, Vector((sx * .10, -.2, 1)), -98 + 52 * p, 4)
        return ball

    def build_ballcurl(self):
        self._lie_down()
        self.exercise_mat(-1.30, 1.02)
        self.pivot_y = self.pb('spine_03').tail.y - .02
        b = self.rig.data.bones
        long, t = (b['thigh_l'].length + b['calf_l'].length) * .993, rad(self.BALL_ROLL[0])
        high = self.BALL + MAT + (self.BALL + self.HEEL) * math.cos(t)
        lo, hi = 5.0, 45.0
        for _ in range(12):                                         # up until shoulders, hips and ankles are on one line
            self.rise = (lo + hi) / 2
            self._bridge_body(1, 0)
            hip, sh = self.head('thigh_l'), self.head('upperarm_l')
            y = hip.y - math.sqrt(long ** 2 - (high - hip.z) ** 2)
            on_line = sh.z + (high - sh.z) * (sh.y - hip.y) / (sh.y - y)
            lo, hi = (self.rise, hi) if hip.z < on_line else (lo, self.rise)
        self.ball_y = y - (self.BALL + self.HEEL) * math.sin(t)
        self.ball_nod = self._rest_head_at(1)
        self.part('Ball', 'frame', self.empty('ball'), lambda bm: sphere(bm, (0, 0, 0), self.BALL, 40, 26))

    def pose_ballcurl(self, p):
        self.moving['ball'].matrix_world = Matrix.Translation(self._ball_body(p))
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            self.plant(s, Vector((sx * .360, sh.y - .490, .030 + MAT)), Vector((-sx * .05, -1, 0)), Vector((sx * .9, 0, .15)))

    # --- superman --------------------------------------------------------------------------------------

    def _belly_down(self, p):
        self.reset()
        self.trunk((0, 0, self.belly_z), 90 - 2 * p)
        self.turn('spine_01', X, -5 * p)
        self.turn('spine_02', X, -5 * p)
        self.turn('spine_03', X, -4 * p)
        self.turn('neck_01', X, -8 + 2 * p)
        self.turn('head', X, -8 + 4 * p)
        b = self.rig.data.bones
        q = 90 - self.leg_fall + (9 + self.leg_fall) * p
        way = Vector((0, math.sin(rad(q)), -math.cos(rad(q))))
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, self.head(f'thigh_{s}') + way * (b['thigh_l'].length + b['calf_l'].length) * .9965 + X * sx * .02, Vector((0, -.05, -1)), q + 58, 3)

    def build_superman(self):
        self.exercise_mat(-1.12, 1.08)
        self.belly_z, self.leg_fall = .12, 0
        for _ in range(3):
            self._belly_down(0)
            self.belly_z -= self._lowest(('pelvis', .22), ('spine_01', .20), ('spine_03', .22)) - .001
            low = min(float(positions(o)[:, 2].min()) for o in self.shoes)
            self.leg_fall += math.degrees((low - MAT - .001) / .92)

    def pose_superman(self, p):
        self._belly_down(p)
        up = 9 * p
        self.shrug(up=18, lean=90)
        b = self.rig.data.bones
        long = (b['upperarm_l'].length + b['lowerarm_l'].length) * .985
        for s, sx in (('l', 1), ('r', -1)):
            sh = self.head(f'upperarm_{s}')
            low = Vector((sh.x + sx * .06, 0, MAT + .030))
            low.y = sh.y - math.sqrt(long ** 2 - .06 ** 2 - (sh.z - low.z) ** 2)
            high = sh + Vector((sx * .06, -math.cos(rad(up)), math.sin(rad(up)))) * long
            at = low.lerp(high, soft(p))
            way = (at - sh).normalized()
            way.z *= soft(p / .25)                                  # flat on the floor until they leave it
            self.plant(s, at, way, Vector((sx * 1, 0, -.2)))

    # --- pike push-up ----------------------------------------------------------------------------------

    def _between(self, ankle, sh, long, trunk):
        """The hips on straight legs from `ankle` and `trunk` away from the shoulders `sh`, the higher one of the two places."""
        v = Vector((0, sh.y - ankle.y, sh.z - ankle.z))
        d = v.length
        x = (long * long - trunk * trunk + d * d) / (2 * d)
        n = Vector((0, v.z, -v.y)).normalized()
        h = math.sqrt(max(long * long - x * x, 0))
        return max((Vector((0, ankle.y, ankle.z)) + v.normalized() * x + n * h * k for k in (-1, 1)), key=lambda q: q.z)

    PIKE_FEET, PIKE_TIP = 1.12, 44

    def _pike(self, sh):
        """Hands on the floor at y = 0, hips high, the shoulders at `sh`."""
        b = self.rig.data.bones
        ankle = Vector((0, self.PIKE_FEET, b['foot_l'].head_local.z + MAT)) + self._rolled(self.PIKE_TIP)
        up = b['upperarm_l'].head_local - self.hip0
        up.x = 0
        hip = self._between(ankle, sh, (b['thigh_l'].length + b['calf_l'].length) * .994, up.length)
        to = sh - hip
        lean = (math.degrees(math.atan2(-to.y, to.z)) - math.degrees(math.atan2(-up.y, up.z))) % 360
        self.reset()
        self.trunk(hip, lean)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -10)
        self.shrug(up=10, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, ankle + X * sx * .100, Vector((sx * .05, -1, -.6)), self.PIKE_TIP, 4)
            self.bend_toes(s, -self.PIKE_TIP)
        return self.head('upperarm_l')

    def _pike_at(self, goal):
        """The raised shoulder blades move the joint, so aim a little beside it."""
        aim = Vector((0, goal.y, goal.z))
        for _ in range(4):
            sh = self._pike(aim)
            aim += Vector((0, goal.y - sh.y, goal.z - sh.z))

    def build_pikepushup(self):
        self.exercise_mat(-.44, 1.32)
        r = self.reach('l', .992) - self.grip['l'][0].dot(self.grip['l'][2])
        side = .300 - self.rig.data.bones['upperarm_l'].head_local.x
        r = math.sqrt(r * r - side * side)
        a = rad(36)                                                 # arms and back are one line
        self.pike_top = Vector((0, r * math.sin(a), MAT + .032 + r * math.cos(a)))
        self.pike_low = Vector((0, .010, .34))
        for _ in range(5):                                          # down until the head is just above the mat
            self._pike_at(self.pike_low)
            self.pike_low.z += .012 - self._lowest(('head', .17))

    def pose_pikepushup(self, p):
        self._pike_at(self.pike_top.lerp(self.pike_low, p) + Vector((0, -.022, 0)) * math.sin(math.pi * p))
        for s, sx in (('l', 1), ('r', -1)):
            self.plant(s, Vector((sx * .300, 0, MAT + .032)), Vector((-sx * .10, -1, 0)), Vector((sx * .75, 1, .10)))

    # --- handstand push-up -----------------------------------------------------------------------------

    WALL = -.235                    # the wall behind the back, seen from the wrists

    def _upside_down(self, sh, wall=None):
        """In a handstand, straight from the shoulders to the heels, which lean on the wall."""
        b = self.rig.data.bones
        up = b['upperarm_l'].head_local - self.hip0
        up.x = 0
        long = (b['thigh_l'].length + b['calf_l'].length) * .9965
        lo, hi = 176.0, 200.0
        for _ in range(16):                                         # lean until the heels touch
            lean = (lo + hi) / 2
            r = Matrix.Rotation(rad(lean), 3, 'X')
            hip = sh - r @ up
            ankle = hip - r @ Vector((0, 0, long))
            lo, hi = (lean, hi) if ankle.y > self.heel_line else (lo, lean)
        self.reset()
        self.trunk(hip, lean)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -9)
        self.shrug(up=12, lean=lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * .060, ankle.y, ankle.z)), r @ Vector((0, -1, 0)), lean + 8, 3)
        return self.head('upperarm_l')

    def _handstand_at(self, goal):
        aim = Vector((0, goal.y, goal.z))
        for _ in range(3):
            sh = self._upside_down(aim)
            aim += Vector((0, goal.y - sh.y, goal.z - sh.z))

    PAD_HIGH = .045

    def build_handstandpushup(self):
        r = self.reach('l', .992) - self.grip['l'][0].dot(self.grip['l'][2])
        side = .290 - self.rig.data.bones['upperarm_l'].head_local.x
        self.stand_top = Vector((0, .010, MAT + .032 + math.sqrt(r * r - side * side)))
        self.heel_line = self.WALL + .06
        for _ in range(3):
            self._handstand_at(self.stand_top)
            self.heel_line += self.WALL + .001 - min(float(positions(o)[:, 1].min()) for o in self.shoes)
        self.stand_low = Vector((0, .040, .34))
        for _ in range(5):                                          # the head only touches the pad
            self._handstand_at(self.stand_low)
            self.stand_low.z += self.PAD_HIGH + .001 - self._lowest(('head', .17))
        head = self.head('head').y
        self.exercise_mat(self.WALL + .01, .62)
        self.box('Head pad', (.30, .28, self.PAD_HIGH), (0, head + .02, MAT + self.PAD_HIGH / 2), 'pad', bevel=.016)
        self.box('Wall', (1.15, .05, 2.02), (0, self.WALL - .025, 1.01), 'frame', bevel=.006)

    def pose_handstandpushup(self, p):
        self._handstand_at(self.stand_top.lerp(self.stand_low, p) + Vector((0, .020, 0)) * math.sin(math.pi * p))
        for s, sx in (('l', 1), ('r', -1)):
            self.plant(s, Vector((sx * .290, 0, MAT + .032)), Vector((-sx * .12, -1, 0)), Vector((sx * .75, -.65, .10)))

    # --- box jump --------------------------------------------------------------------------------------

    def _free_arms(self, swing, bent, wide=.25):
        for s, sx in (('l', 1), ('r', -1)):
            a, e = rad(swing), rad(swing + bent)
            self.arm(s, Vector((sx * wide, -math.sin(a), -math.cos(a))), Vector((sx * .12, -math.sin(e), -math.cos(e))), self._thumb_side(sx, e), False)
            self.fingers(s, self.loose)

    JUMP_ROUND, BOX_AT, OFF, ON = 4.9, -.56, 1.17, 1.59            # seconds; where the ankles stand on the box; in the air from, to

    def build_boxjump(self):
        h, y = self.BOX, self.BOX_AT - .105
        self.box('Box', (.62, .44, h - .022), (0, y, (h - .022) / 2), 'frame', bevel=.012)
        self.box('Box top', (.60, .42, .024), (0, y, h - .012), 'rubber', bevel=.008)

    def pose_boxjump(self, p):
        """Arms swing, both feet land whole on the box, stand up, step down one foot after the other."""
        t, h, z0 = p * self.JUMP_ROUND, self.BOX, self.rig.data.bones['foot_l'].head_local.z
        top, air = self._standing(), self.ON - self.OFF
        up0, up1, y0, y1 = .060, h - .150, -.05, self.BOX_AT + .14
        v = (up1 - up0 + G * air * air / 2) / air
        vy = (y1 - y0) / air
        flying = self.OFF < t < self.ON
        if flying:
            a = t - self.OFF
            y, z = y0 + vy * a, up0 + v * a - G * a * a / 2
        elif t <= self.OFF:
            way = (0, .20, .80, .90, self.OFF)
            y, z = flow(t, way, (0, 0, .13, .13, y0), {4: vy}), flow(t, way, (0, 0, -.30, -.30, up0), {4: v})
        else:
            way = (self.ON, 1.79, 1.93, 2.65, 2.92, 3.30, 3.68, 4.25, self.JUMP_ROUND)
            y = flow(t, way, (y1, self.BOX_AT + .07, self.BOX_AT + .07, self.BOX_AT, self.BOX_AT, self.BOX_AT + .08, -.20, 0, 0), {0: vy})
            z = flow(t, way, (up1, h - .30, h - .30, h, h, h - .10, .040, 0, 0), {0: v - G * air})
        lean = flow(t, (0, .20, .80, .90, self.OFF, 1.40, self.ON, 1.79, 1.93, 2.65, 2.92, 3.30, 3.68, 4.25, self.JUMP_ROUND), (2, 2, 42, 42, 12, 24, 34, 39, 39, 2, 3, 17, 20, 5, 2))
        feet = {}
        down = {'r': 2.95, 'l': 3.80}                               # when each foot leaves the box
        for s, off in down.items():
            if t <= self.ON:
                tip = flow(t, (0, 1.0, self.OFF, 1.30, 1.45, self.ON), (0, 0, 46, 40, 8, 0))
                q = self._rolled(max(tip, 0)) * (1 - soft((t - self.OFF) / .25))
                a = flow(t, (0, self.OFF, 1.38, self.ON), (0, 0, .52, 1))
                q = q + Vector((0, self.BOX_AT * a, z0 + flow(t, (0, self.OFF, 1.37, 1.48, self.ON), (0, 0, h + .13, h + .09, h))))
                toes = tip if t < self.OFF else tip * .3
            else:
                k = t - off
                tip = flow(k, (0, .16, .45, .72, .94), (0, 18, 34, 34, 0))
                q = Vector((0, flow(k, (0, .28, .50, .72), (self.BOX_AT, -.28, -.05, 0)), z0 + flow(k, (0, .14, .28, .50, .72), (h, h + .055, h + .035, .17, 0))))
                on = soft((k - .55) / .17) if k < .72 else 1
                q, toes = q + self._rolled(tip) * on, tip * on
            feet[s] = q, tip, toes
        self._whole((0, y, top + z), lean, feet, flying=flying)
        self._free_arms(flow(t, (0, .20, .76, .84, 1.00, 1.16, 1.30, self.ON, 1.93, 2.65, 3.10, 3.68, 4.30, self.JUMP_ROUND), (4, 4, -40, -39, 6, 60, 80, 56, 42, 5, 2, -8, 2, 4)),
                        flow(t, (0, .20, .76, .84, 1.00, 1.16, 1.30, self.ON, 1.93, 2.65, 3.10, 3.68, 4.30, self.JUMP_ROUND), (16, 16, 24, 24, 34, 44, 52, 60, 56, 18, 20, 24, 18, 16)))

    # --- sled push -------------------------------------------------------------------------------------

    PUSH_LEAN = 50
    PUSHED = .60                    # how far a foot goes back while it pushes

    def _push_feet(self, w):
        """Short steps on the balls of the feet, all of them behind the hips."""
        w, on, first, last = w % 1.0, .60, -.13, self.PUSHED - .13
        if w < on:
            return first + (last - first) * w / on, 0, flow(w, (0, .14, .36, on), (26, 20, 24, 50), {3: 150}), 1
        s = (w - on) / (1 - on)
        m = (last - first) * (1 - on) / on
        y = last * (1 + 2 * s) * (1 - s) ** 2 + m * s * (1 - s) ** 2 + first * s * s * (3 - 2 * s) + m * s * s * (s - 1)
        return y, .055 * math.sin(math.pi * s) ** 1.2, flow(s, (0, .2, 1), (50, 56, 26), {0: 40}), 1 - .8 * math.sin(math.pi * s)

    def _push_body(self):
        self.reset()
        self.trunk((0, 0, .790), self.PUSH_LEAN)
        for n, a in (('spine_01', 1), ('spine_02', 1), ('neck_01', -10), ('head', -12)):
            self.turn(n, X, a)
        self.shrug(back=-5, up=-3, lean=self.PUSH_LEAN)

    def build_sledpush(self):
        self._push_body()
        sh, r = self.head('upperarm_l'), self.reach('l', .985)
        a, x = rad(66), .235                                        # how far the arms point forward
        way = math.sqrt(r * r - (x - sh.x) ** 2)
        g = self.sled_grip = Vector((x, sh.y - way * math.sin(a), sh.z - way * math.cos(a)))
        y, back, front = g.y, g.y + .16, g.y - .84
        for sx in (-1, 1):
            self.box(f'Runner {sx}', (.075, back - front, .030), (sx * .30, (back + front) / 2, .015), 'steel', bevel=.008)
            self.box(f'Side {sx}', (.055, back - front - .10, .055), (sx * .30, (back + front) / 2, .058), 'frame', bevel=.010)
            self.box(f'Foot {sx}', (.10, .055, .055), (sx * .265, y, .058), 'frame', bevel=.010)
            self.rod(f'Post {sx}', (sx * x, y, .05), (sx * x, y, g.z + .165), .0215, 'steel', bevel=.004)
            self.rod(f'Post grip {sx}', (sx * x, y, g.z - .10), (sx * x, y, g.z + .135), .0225, 'rubber', bevel=.004)
        for i, at in enumerate((back - .10, y - .36, front + .09)):
            self.box(f'Cross {i}', (.60, .060, .045), (0, at, .058), 'frame', bevel=.010)
        self.box('Deck', (.20, .62, .030), (0, y - .36, .088), 'frame', bevel=.008)
        self.rod('Horn', (0, y - .36, .09), (0, y - .36, .46), .025, 'steel', bevel=.004)
        for i in range(4):
            self.rod(f'Plate {i}', (0, y - .36, .106 + .058 * i), (0, y - .36, .160 + .058 * i), .225, 'rubber', bevel=.010)
            self.rod(f'Plate hub {i}', (0, y - .36, .104 + .058 * i), (0, y - .36, .162 + .058 * i), .046, 'steel', bevel=.002)
        self._lane(self.STEPS / 2 * self.PUSHED / .60, front - .05, .76, wide=1.0, line=.46, rise=y + .02)

    def pose_sledpush(self, p):
        """The body keeps one angle, only the legs work."""
        w = p * self.STEPS / 2
        self._push_body()
        self._lane_goes(w * self.PUSHED / .60)
        z0 = self.rig.data.bones['foot_l'].head_local.z
        for s, sx, k in (('l', 1, w), ('r', -1, w + .5)):
            y, up, tip, toes = self._push_feet(k)
            self.leg(s, Vector((sx * .105, y, z0 + up)) + self._rolled(tip), Vector((sx * .10, -1, .15)), tip, 5)
            self.bend_toes(s, -tip * toes)
            self.hold(s, Vector((sx * self.sled_grip.x, *self.sled_grip.yz)), Z, Vector((0, -1, .12)), Vector((sx * .7, .1, -.7)), .35)
