# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with a kettlebell."""
import math

from mathutils import Matrix, Quaternion, Vector

import momentum
from scene import DOWN_FIRST, MAT, UP_FIRST, X, Y, Z, flow, rad, soft, swing, update

EXERCISES = {
    'kbswing': dict(id='kettlebell-swing', name='Swing', equipment='Kettlebell', working=['glutes', 'hamstrings'], helping=['lower back'],
        beats=[(1.45, 1), (0, 1), (1.45, 0), (0, 0)], az=100, el=8, at=(0, -.16, .92), dist=10.0, lens=92, keys=49),
    'kbpress': dict(id='kettlebell-overhead-press', name='Overhead press', equipment='Kettlebell', working=['front delts', 'side delts'], helping=['triceps'],
        beats=UP_FIRST, az=26, el=7, at=(0, 0, 1.06), dist=10.6, lens=90),
    'kbrow': dict(id='kettlebell-row', name='One-arm row', equipment='Kettlebell', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=126, el=14, at=(0, -.02, .7), dist=9.2, lens=92),
    'kbgoblet': dict(id='kettlebell-goblet-squat', name='Goblet squat', equipment='Kettlebell', working=['quads'], helping=['glutes'],
        beats=DOWN_FIRST, az=48, el=8, at=(0, -.02, .9), dist=9.6, lens=90),
    'kbrdl': dict(id='kettlebell-romanian-deadlift', name='Romanian deadlift', equipment='Kettlebell', working=['hamstrings', 'glutes'], helping=['lower back'],
        beats=DOWN_FIRST, az=98, el=8, at=(0, .02, .9), dist=10.0, lens=95),
    'getup': dict(id='kettlebell-turkish-get-up', name='Turkish get-up', equipment='Kettlebell', working=['front delts', 'side delts', 'abs'], helping=['obliques', 'glutes', 'triceps', 'quads'],
        beats=[(1.2, 1), (0, 1), (1.2, 0), (0, 0)], az=30, el=12, at=(-.05, 0, .98), dist=13.4, lens=95, keys=49),
}


def steady(x, ramp=.22):
    """0 to 1 with a short start and stop and the same speed between them: the lowest top speed."""
    x = min(max(x, 0), 1)
    v = 1 / (1 - ramp)
    return v * x * x / (2 * ramp) if x < ramp else 1 - v * (1 - x) ** 2 / (2 * ramp) if x > 1 - ramp else v * (x - ramp / 2)


class Kettlebells:
    # --- used by several of the following --------------------------------------------------------------

    def kettlebell(self, r=.098):
        """The handle lies along X in the middle of the empty `bell`, the ball hangs below it."""
        bell, down = self.empty('bell'), -(r + .072)
        self.ball('Kettlebell', (0, 0, down), r, 'rubber', bell)
        self.rod('Kettlebell foot', (0, 0, down - r - .002), (0, 0, down - r * .80), r * .66, 'rubber', bell, bevel=.004)
        self.rod('Handle', (-.052, 0, 0), (.052, 0, 0), .0165, 'steel', bell)
        for sx in (-1, 1):
            self.ball(f'Handle corner {sx}', (sx * .052, 0, 0), .0168, 'steel', bell)
            self.rod(f'Handle side {sx}', (sx * .052, 0, 0), (sx * .072, 0, down + r * .62), .0168, 'steel', bell)
        return bell

    def _racked(self, s, at, axis, e, hang=52):
        """The ball of a kettlebell lies on the back of the forearm: `hang` degrees away from its line."""
        e = Vector(e).normalized()
        axis = (Vector(axis) - e * Vector(axis).dot(e)).normalized()
        dorsal = axis.cross(e) if s == 'l' else e.cross(axis)
        z = (e * math.cos(rad(hang)) - dorsal * math.sin(rad(hang))).normalized()     # away from the ball
        x = axis
        m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        m.translation = at
        self.moving['bell'].matrix_world = m

    # --- swing -----------------------------------------------------------------------------------------

    SWING_TOE, SWING_GRIP = 30, .038                                # feet turned out; each hand from the middle of the handle

    def build_kbswing(self):
        self.kettlebell(.085)

    def pose_kbswing(self, p):
        """Two swings to a round, starting behind the legs. momentum.py has worked out hips, trunk, arms and bell from gravity and the
        push of the hips; here the body only takes these places."""
        forward, up, lean, arms, ball, pull = momentum.at('swing', (p * 2 + momentum.Swing.TURN) % 1)
        half = momentum.Swing.HALF
        self.reset()
        self.trunk(Vector((0, -forward, up)), lean)
        self.turn('neck_01', X, -.18 * lean)
        self.turn('head', X, -.22 * lean)
        self.KNEES_OUT = 12                                         # room for the arms
        self.feet((half, 0), self.SWING_TOE)
        self.shrug(back=-2 - 3 * pull, lean=lean)                   # the bell draws the shoulders along
        sh = (self.head('upperarm_l') + self.head('upperarm_r')) / 2
        a = rad(arms)
        way = Vector((0, -math.sin(a), -math.cos(a)))
        far = math.sqrt(self.reach('l', .993) ** 2 - (self.head('upperarm_l').x - self.SWING_GRIP) ** 2)
        at = sh + way * far
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.SWING_GRIP, X * -sx, way, Vector((sx, math.cos(a) * .6, -math.sin(a) * .6)), 0)
        m = Matrix.Rotation(-rad(ball), 4, 'X')
        m.translation = at
        self.moving['bell'].matrix_world = m

    # --- overhead press --------------------------------------------------------------------------------

    def build_kbpress(self):
        self.kettlebell()

    def pose_kbpress(self, p):
        self._stand(-1)
        self.turn('head', X, 2)
        self.turn('clavicle_l', Y, -18 * p)
        d = swing((.52, -.50, -.78), (.07, -.02, 1), p)
        t = rad(78 - 62 * p)                                        # the palm turns from the side to the front
        e, axis = Vector((-.06 * (1 - p), -.02 + .04 * p, 1)), Vector((-math.cos(t), math.sin(t), 0))
        at = self.arm('l', d, e, axis, False)
        self._racked('l', at, axis, e, 58 - 4 * p)
        self._arm_out('r')

    # --- one-arm row -----------------------------------------------------------------------------------

    def build_kbrow(self):
        self.kettlebell(.098)

    def pose_kbrow(self, p):
        self._row_stance(52, (0, .14, .820), -.32, .46, p)
        d = self.bend('l', (.17, -.06, -1), (.36, .95, -.10), p)
        at = self.arm('l', d, Vector((.09, -.10 - .06 * p, -1)), -Y, False)
        m = Matrix.Rotation(rad(-90), 4, 'Z')
        m.translation = at
        self.moving['bell'].matrix_world = m
        self._hand_on_thigh('r', .330)

    # --- goblet squat ----------------------------------------------------------------------------------

    def build_kbgoblet(self):
        self.reset()
        self.kettlebell()
        co = self.torso()
        z = 1.205                                                   # the ball lies on the breastbone
        chest = float(co[(abs(co[:, 0]) < .08) & (abs(co[:, 2] - z) < .08), 1].min())
        self.tip = Matrix.Rotation(rad(-14), 3, 'X')                # the handle a little closer to the chin
        self.bar_rest = Vector((0, chest - .098 - .004, z)) + self.tip @ Z * .170
        self.UPRIGHT, self.balance = (1, 3), Vector((0, -.110, 1.30))

    def pose_kbgoblet(self, p):
        at, r = self._squat_body(p)
        r = r @ self.tip
        m = r.to_4x4()
        m.translation = at
        self.moving['bell'].matrix_world = m
        self.shrug(back=-8, lean=self.lean)
        for s, sx in (('l', 1), ('r', -1)):                         # by the sides of the handle
            self.hold(s, at + r @ Vector((sx * .060, 0, -.050)), r @ Vector((-sx * .10, 0, 1)), r @ Vector((-sx * .30, -1, .2)), r @ Vector((sx * .45, .25, -1)))

    # --- romanian deadlift -----------------------------------------------------------------------------

    def build_kbrdl(self):
        self.kettlebell(.088)
        self.BAR_LINE, self.HIP_WIDE = -.176, .160
        self._straight(self.HINGE, .040, .070, .05)

    def pose_kbrdl(self, p):
        at = self._pull(p)
        self.moving['bell'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * .040, X * -sx, -Z, Vector((sx, .6, .1)), .5)

    # --- turkish get-up --------------------------------------------------------------------------------

    GETUP = 14.8                    # seconds for one round

    # Seven stations. Hips: where, which way the spine leaves them, which way they face. Chest: the same without a place.
    # Then the ankles with the tip of the foot and the way the knee points, and the right wrist.
    STATIONS = [
        dict(p=0, hip=(0, 0, .138), up=(0, 1, .02), front=(0, 0, 1), chest=(0, 1, .02), face=(0, 0, 1),
             l=(.17, -.43, 0, 0, (.10, -.4, 1)), r=(-.33, -.79, 0, -80, (-.1, -.2, 1)), hand=(-.50, .12, .030)),
        dict(p=.13, hip=(.005, 0, .146), up=(-.10, .93, .34), front=(-.22, -.34, .9), chest=(-.34, .66, .66), face=(-.52, -.60, .55),
             l=(.17, -.43, 0, 0, (.10, -.4, 1)), r=(-.33, -.79, 0, -80, (-.1, -.2, 1)), hand=(-.50, .12, .030)),
        dict(p=.24, hip=(.010, 0, .158), up=(-.16, .62, .76), front=(-.16, -.78, .62), chest=(-.42, .34, .84), face=(-.36, -.88, .20),
             l=(.17, -.43, 0, 0, (.10, -.4, 1)), r=(-.33, -.79, 0, -80, (-.1, -.2, 1)), hand=(-.50, .12, .030)),
        dict(p=.34, hip=(.020, -.02, .370), up=(-.28, .70, .66), front=(-.10, -.70, .70), chest=(-.46, .42, .78), face=(-.30, -.90, .30),
             l=(.17, -.43, 0, 0, (.10, -.5, 1)), r=(-.33, -.79, 0, -38, (-.1, -.2, 1)), hand=(-.50, .12, .030)),
        dict(p=.62, hip=(.010, .02, .541), up=(-.62, .10, .78), front=(-.10, -1, .05), chest=(-.72, -.02, .69), face=(-.10, -1, -.05),
             l=(.17, -.43, 0, 0, (.10, -1, .3)), r=(-.10, .42, .058, 64, (0, -1, -.6)), hand=(-.50, .12, .030)),
        dict(p=.73, hip=(.005, .01, .520), up=(0, 0, 1), front=(0, -1, 0), chest=(0, .02, 1), face=(0, -1, 0),
             l=(.17, -.43, 0, 0, (.06, -1, .3)), r=(-.10, .42, .058, 64, (0, -1, -.6)), hand=(-.42, -.02, .52)),
        dict(p=1, hip=(.010, -.41, 0), up=(0, 0, 1), front=(0, -1, 0), chest=(0, .01, 1), face=(0, -1, 0),
             l=(.12, -.43, 0, 0, (.08, -1, 0)), r=(-.11, -.43, 0, 0, (-.08, -1, 0)), hand=(-.42, -.45, .92)),
    ]

    @staticmethod
    def _facing(up, front):
        """The turn that brings a standing body to this spine and this front."""
        up = Vector(up).normalized()
        front = Vector(front)
        front = (front - up * front.dot(up)).normalized()
        return Matrix((up.cross(front), -front, up)).transposed().to_quaternion()

    def build_getup(self):
        self.kettlebell(.090)
        self.box('Mat', (1.10, 1.95, MAT), (-.10, -.02, MAT / 2), 'frame', bevel=.004)

    def pose_getup(self, p):
        """The left arm stays straight up all the way, the eyes on the bell. Down again on the same way."""
        t, up, stay = p * self.GETUP, self.GETUP / 2 - .8, .8
        p = max(min(t / up, 1, (self.GETUP - stay - t) / up), 0)
        rows = self.STATIONS
        i = max(k for k, row in enumerate(rows[:-1]) if row['p'] <= p + 1e-9)
        a, b = rows[i], rows[i + 1]
        x = (p - a['p']) / (b['p'] - a['p'])
        k = soft(x)
        z0, stand = self.rig.data.bones['foot_l'].head_local.z + MAT, self._standing() + MAT
        place = lambda row: Vector((*row['hip'][:2], row['hip'][2] or stand))
        hip = place(a).lerp(place(b), k)
        if i == 3:                                                  # high enough for the knee to pass below
            hip.z = a['hip'][2] + (b['hip'][2] - a['hip'][2]) * soft(x / .6)
        if i == 5:                                                  # up over the front foot, the back foot follows late
            hip = Vector((.005 + .005 * k, .01 - .42 * soft(x / .62), rows[5]['hip'][2] + (stand - rows[5]['hip'][2]) * soft((x - .06) / .66)))
        body = self._facing(a['up'], a['front']).slerp(self._facing(b['up'], b['front']), k)
        chest = self._facing(a['chest'], a['face']).slerp(self._facing(b['chest'], b['face']), k)
        if i == 5:
            lean = Matrix.Rotation(rad(17 * math.sin(math.pi * soft(x / .75))), 3, 'X').to_quaternion()
            body, chest = lean @ body, lean @ chest
        self.reset()
        pelvis = self.pb('pelvis')
        pelvis.matrix = Matrix.Translation(hip) @ body.to_matrix().to_4x4() @ Matrix.Translation(-self.hip0) @ pelvis.bone.matrix_local
        update()
        bend = body.inverted() @ chest                              # shared by the three parts of the spine
        for n, share in (('spine_01', .34), ('spine_02', .70), ('spine_03', 1.0)):
            q = self.pb(n)
            m = ((body @ Quaternion().slerp(bend, share)).to_matrix() @ q.bone.matrix_local.to_3x3()).to_4x4()
            m.translation = q.head
            q.matrix = m
            update()
        # legs
        for s, sx in (('l', 1), ('r', -1)):
            u, v = a[s], b[s]
            y = x
            if i == 5:
                y = min(max((x - .40) / .56, 0), 1) if s == 'r' else 0 if x < .5 else (x - .5) / .5
            h = flow(steady(y, .15), (0, .167, .333, .5, .667, .833, 1), (0, .17, .425, .605, .746, .86, 1)) if i == 3 else soft(y)     # so that the leg turns evenly
            at = Vector(u[:3]).lerp(Vector(v[:3]), h) + Z * z0
            tip = u[3] + (v[3] - u[3]) * (soft((h - .55) / .45) if i == 3 else h)      # the toes come down last
            if u[:2] != v[:2] or i == 5:
                at.z += (.22 if i == 3 else .09 if s == 'r' else .012) * math.sin(math.pi * h)
            if i == 5 and s == 'r':                                 # the back foot pushes from its toes first
                push = soft(x / .5)
                at += self._rolled(tip) * push * (1 - h)
            if i == 3 and s == 'r':
                at.x -= .16 * math.sin(math.pi * h)
            pole = Vector(u[4]).lerp(Vector(v[4]), h)
            if i == 3 and s == 'r':
                pole = pole + Vector((-.8, -.3, .4)) * math.sin(math.pi * h)
            self.leg(s, at, pole, tip, 4)
            if s == 'r' and i >= 3:
                self.bend_toes(s, -min(max(tip, 0), 64))
        # the arm with the bell, straight up from the shoulder
        q = self.pb('head')
        self.shrug(up=0)
        sh = self.head('upperarm_l')
        axis = Vector((-1, .02, 0))
        at = self.arm('l', Vector((.085, .02, 1)), Vector((-.035, 0, 1)), axis, False)
        self._racked('l', at, axis, Z)
        # the eyes stay on the bell until standing
        see = (at - q.head).normalized()
        look = soft((p - .80) / .18)
        up = chest @ Z
        see = (see * (1 - look) * .75 + (chest @ -Y) * (.45 + .55 * look)).normalized()
        turn = self._facing((up * .8 + Z * .2) - see * (up * .8 + Z * .2).dot(see), see)
        for n, share in (('neck_01', .45), ('head', 1.0)):
            q = self.pb(n)
            m = (chest.slerp(turn, share).to_matrix() @ q.bone.matrix_local.to_3x3()).to_4x4()
            m.translation = q.head
            q.matrix = m
            update()
        # the right hand: on the floor until the body is up
        off = soft((p - .62) / .20)
        sh = self.head('upperarm_r')
        floor = Vector((*rows[0]['hand'][:2], rows[0]['hand'][2] + MAT))
        way = Vector((-.24, .05, -1)).normalized()
        hang = sh + way * (self.pb('upperarm_r').bone.length + self.pb('lowerarm_r').bone.length) * .985
        wrist = floor.lerp(hang, off)
        pole = Vector((-.60, .70, -.25)).lerp(Vector((-.3, 1, 0)), soft((p - .12) / .13))
        self._hand_at('r', wrist, Vector((.6, -.8, 0)).lerp(Vector((.3, -1, 0)), off), Vector((-.8, -.55, 0)).lerp(way, off), pole, 1 - soft(off / .8))
