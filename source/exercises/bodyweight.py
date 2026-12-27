# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises on the floor, on a bar and on parallel bars."""
import math

from mathutils import Matrix, Vector

from scene import DOWN_FIRST, HOLD, UP_FIRST, X, Y, Z, frame3, rad, soft, update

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
}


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
            self.leg(s, hip + Vector((sx * .115, .20, -.80)), Vector((sx * .05, -1, 0)), 48)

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
