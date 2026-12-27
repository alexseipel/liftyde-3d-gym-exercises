# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercises with a barbell."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, positions, rad, rounded, soft, update

EXERCISES = {
    'squat': dict(id='barbell-squat', name='Squat', equipment='Barbell', working=['quads', 'glutes'], helping=['inner thighs', 'hamstrings', 'outer hips', 'lower back'],
        beats=DOWN_FIRST, az=52, el=9, at=(0, -.05, .86), dist=8.2, lens=95),
    'bench': dict(id='barbell-bench-press', name='Bench press', equipment='Barbell', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=42, el=20, at=(0, .16, .66), dist=9.6, lens=94),
    'rdl': dict(id='barbell-romanian-deadlift', name='Romanian deadlift', equipment='Barbell', working=['hamstrings', 'glutes'], helping=['lower back'],
        beats=DOWN_FIRST, az=118, el=9, at=(0, -.06, .84), dist=8.9, lens=95),
    'deadlift': dict(id='barbell-deadlift', name='Deadlift', equipment='Barbell', working=['glutes', 'hamstrings'], helping=['lower back', 'quads', 'traps'],
        beats=UP_FIRST, az=112, el=10, at=(0, -.06, .84), dist=8.9, lens=95),
    'press': dict(id='barbell-overhead-press', name='Overhead press', equipment='Barbell', working=['front delts'], helping=['side delts', 'triceps'],
        beats=UP_FIRST, az=50, el=9, at=(0, -.05, 1.12), dist=10.0, lens=95),
    'row': dict(id='barbell-row', name='Bent-over row', equipment='Barbell', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=128, el=20, at=(0, -.10, .74), dist=8.6, lens=95),
    'thrust': dict(id='barbell-hip-thrust', name='Hip thrust', equipment='Barbell', working=['glutes'], helping=['hamstrings', 'quads'],
        beats=UP_FIRST, az=60, el=12, at=(0, -.10, .42), dist=8.6, lens=95),
}


class Barbell:
    # --- back squat ---------------------------------------------------------------------------------

    STANCE, TOE = .185, 20          # ankle half width (hips-to-shoulders wide), toes turned out
    BAR_GRIP, ELBOW, WRIST = .325, (0, .12), .65  # hands just outside the shoulders, elbows pointing down
    MIDFOOT = -.076                 # from the ankle joint, half way along the shoe
    UPRIGHT = (8, -5)               # shin and thigh at the top, degrees from vertical
    SQUAT_BENT = (32, 93)           # and at the bottom

    def build_squat(self):
        self.barbell()
        # The bar rests on the upper traps: just behind the neck, on the skin.
        self.reset()
        co = positions(self.body)
        z = self.sc['shelf']                                     # each figure says where its shelf is
        band = (abs(co[:, 2] - z) < .012) & (abs(co[:, 0]) < .13)
        self.bar_rest = Vector((0, float(co[band, 1].max()) + .012, z))

    def pose_squat(self, p):
        self._bar_on_back(*self._squat_body(p))

    def _bar_on_back(self, at, r):
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.turn(f'clavicle_{s}', Z, sx * 9)                 # shoulder blades together
            self.hold(s, at + X * sx * self.BAR_GRIP, X * -sx, r @ Vector((-sx * .10, -.38, 1)), r @ Vector((sx * self.ELBOW[0], self.ELBOW[1], -1)), self.WRIST)
        update()

    def _squat_body(self, p):
        """Legs and trunk. Returns where the load at `bar_rest` is now, and how the trunk is turned."""
        self.reset()
        b = self.rig.data.bones
        shin, thigh = b['calf_l'].length, b['thigh_l'].length
        ankle_z = b['foot_l'].head_local.z
        a0, b0 = self.UPRIGHT
        a1, b1 = self.SQUAT_BENT
        phi, psi = rad(a0 + (a1 - a0) * p ** .85), rad(b0 + (b1 - b0) * p)       # shin forward, thigh back from vertical
        k = math.cos(rad(self.TOE))
        y = (-shin * math.sin(phi) + thigh * math.sin(psi)) * k
        z = ankle_z + shin * math.cos(phi) + thigh * math.cos(psi)
        side = self.STANCE - b['thigh_l'].head_local.x
        z = min(z, ankle_z + math.sqrt(((shin + thigh) * .9965) ** 2 - side * side - y * y))
        # Lean so that the bar stays over the middle of the foot.
        arm = self.bar_rest - self.hip0
        lo, hi = -10.0, 75.0
        for _ in range(40):
            mid = (lo + hi) / 2
            v = Matrix.Rotation(rad(mid), 3, 'X') @ arm
            lo, hi = (mid, hi) if y + v.y > self.MIDFOOT else (lo, mid)
        self.lean = mid
        self.trunk((0, y, z), mid)
        self.turn('neck_01', X, -.22 * mid)
        self.turn('head', X, -.28 * mid)
        self.feet((self.STANCE, 0), self.TOE)
        r = Matrix.Rotation(rad(mid), 3, 'X')
        return Vector((0, y, z)) + r @ (self.bar_rest - self.hip0), r

    # --- barbell bench press ------------------------------------------------------------------------

    BENCH_GRIP = .365               # half the grip: about 1.8 times the distance between the shoulder joints
    TOUCH = .165                    # where the bar meets the chest, below the shoulder joints along the trunk
    BENCH_PATH = 1.7                # 1 is a straight line from the shoulders to the chest, more stays longer over the shoulders

    def build_bench(self):
        self.BENCH, self.seat = 0, .550
        self.barbell()
        self._bench_body()
        co = self.torso()
        lying = (abs(co[:, 0]) < .13) & (co[:, 1] > -.10)
        top = float(co[lying, 2].min()) + .006
        self.pad_top = top
        sh = self.head('upperarm_l')
        self.y_top, self.y_low = sh.y - .005, sh.y - self.TOUCH
        spot = (abs(co[:, 0]) < .12) & (abs(co[:, 1] - self.y_low) < .025)
        self.z_low = float(co[spot, 2].max()) + .0142 + .003
        lo, hi = sh.z + .3, sh.z + .7
        for _ in range(12):                                         # as high as nearly straight elbows allow
            mid = (lo + hi) / 2
            self._bench_body()
            self._bench_hand('l', 1, Vector((0, self.y_top, mid)), 0)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            lo, hi = (mid, hi) if math.degrees((u.tail - u.head).angle(l.tail - l.head)) > 9 else (lo, mid)
        self.z_top = lo
        end = self.head('head').y + .24
        self.box('Bench pad', (.29, end + .20, .075), (0, (end - .20) / 2, top - .0375), 'pad', bevel=.026)
        self.box('Rail', (.06, end + .06, .05), (0, (end - .10) / 2, top - .10), 'frame', bevel=.008)
        hooks = self.y_top + .19
        for y in (-.06, hooks):
            self.box(f'Post {y:.2f}', (.06, .06, top - .10), (0, y, (top - .10) / 2), 'frame', bevel=.008)
        self.box('Foot front', (.40, .07, .05), (0, -.06, .025), 'frame', bevel=.01)
        self.box('Foot rear', (1.12, .07, .05), (0, hooks, .025), 'frame', bevel=.01)
        for sx in (-1, 1):
            h = self.z_top - .06
            self.box(f'Upright {sx}', (.05, .06, h), (sx * .535, hooks + .035, h / 2), 'frame', bevel=.008)
            self.box(f'Hook {sx}', (.05, .085, .022), (sx * .535, hooks - .02, h - .05), 'accent', bevel=.005)
            self.box(f'Hook lip {sx}', (.05, .018, .05), (sx * .535, hooks - .062, h - .035), 'accent', bevel=.005)

    def _bench_hand(self, s, sx, at, p):
        hand, up = at + X * sx * self.BENCH_GRIP, Vector((0, .06, 1))
        out = Vector((sx * .95, -.30, -.45)).lerp(self.under(s, hand, up), soft(p * 3))   # long arms turn out, bent arms carry the bar
        self.hold(s, hand, X * -sx, up, out, .35)

    def pose_bench(self, p):
        self._bench_body()
        # Off the chest the bar moves up and back toward the shoulders, then straight up.
        at = Vector((0, self.y_top + (self.y_low - self.y_top) * p ** self.BENCH_PATH, self.z_top + (self.z_low - self.z_top) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._bench_hand(s, sx, at, p)
        update()

    # --- Romanian deadlift --------------------------------------------------------------------------

    HANG_GRIP = .285                # half the grip, just outside the legs
    HIP_WIDE, HIP_TOE = .130, 8     # feet hip-width apart, toes almost straight on
    LEGS_WIDE = .30                 # how far to the side the legs can meet the bar

    def build_rdl(self):
        self.barbell()
        self._straight(self.HINGE, self.HANG_GRIP)

    def _hang(self, s, sx, at, half, pole):
        self.hold(s, at + X * sx * half, X * -sx, Vector((0, 0, -1)), pole, 1.0)

    # The bar goes straight up and down over the middle of the foot, close to the legs. Knees and trunk follow a list of
    # (knee bend, lean of the trunk, gap to the legs in mm); the shins lean just as far as it takes to leave that gap.
    BAR_LINE = -.094
    HINGE = [(4, 5, 7), (13, 23, 8), (21, 41, 10), (26, 58, 15), (29, 73, 24)]

    def _straight(self, ways, half, thick=.0142, inner=0.0, turns=.35):
        """Work out the whole movement once, in even steps: bar or bells hang from long arms on one vertical line.
        turns: how much a turn of the trunk counts beside the way of the bar, in metres per radian."""
        ways, self.pull = np.array(ways, float), dict(half=half, thick=thick, inner=inner)
        fine = np.linspace(0, 1, 31)
        knee, lean, gap = (rounded(fine, np.linspace(0, 1, len(ways)), ways[:, i]) for i in range(3))
        shin = rounded(fine, fine, np.array([self._shin(*v) for v in zip(knee, lean, gap / 1000)]))
        for _ in range(5):                                          # smooth, but the knees are out of the way in time
            high, room = np.array([(at.z, self._room(at)) for at in (self._bent(*v) for v in zip(shin, knee, lean))]).T
            shin = shin - 2 * rounded(fine, fine, np.degrees(np.maximum(.007 - room, 0) / high), .06)
        way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(high), turns * np.diff(np.radians(lean))))])
        even = lambda v: (lambda p: float(np.interp(p * way[-1], way, v)))
        self.pull.update(shin=even(shin), knee=even(knee), lean=even(lean))

    def _bent(self, shin, knee, lean):
        """Stand like this and say where the bar hangs."""
        self.reset()
        self.trunk(self.legs(shin, knee - shin, self.HIP_WIDE, self.HIP_TOE), lean)
        self.turn('neck_01', X, -.11 * lean)
        self.turn('head', X, -.15 * lean)
        self.feet((self.HIP_WIDE, 0), self.HIP_TOE)
        self.shrug(back=4, lean=lean)
        sh, r, y = self.head('upperarm_l'), self.reach('l'), self.BAR_LINE
        return Vector((0, y, sh.z - math.sqrt(r * r - (y - sh.y) ** 2 - (self.pull['half'] - sh.x) ** 2)))

    def _room(self, at):
        """Between the bar and the legs behind it."""
        co, r = self.torso(), self.pull['thick'] + .03
        co = co[(abs(co[:, 0]) < self.LEGS_WIDE) & (abs(co[:, 0]) > self.pull['inner']) & (abs(co[:, 2] - at.z) < r)]
        return float((np.hypot(co[:, 1] - at.y, co[:, 2] - at.z) * np.where(co[:, 1] < at.y, -1, 1)).min()) - self.pull['thick'] if len(co) else .03

    def _shin(self, knee, lean, gap):
        lo, hi = -8.0, 18.0
        for _ in range(8):
            shin = (lo + hi) / 2
            lo, hi = (lo, shin) if self._room(self._bent(shin, knee, lean)) < gap else (shin, hi)
        return shin

    def _pull(self, p):
        return self._bent(self.pull['shin'](p), self.pull['knee'](p), self.pull['lean'](p))

    def pose_rdl(self, p):
        at = self._pull(p)
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._hang(s, sx, at, self.HANG_GRIP, Vector((sx * .5, 1, .1)))
        update()

    # --- standing barbell press ---------------------------------------------------------------------

    PRESS_GRIP = .320               # half the grip, just outside the shoulders

    def build_press(self):
        self.barbell(big=.180, small=0)
        self._press_body(0, 0)
        co = self.torso()
        self.z_low = self.head('clavicle_l').z + .042
        near = (abs(co[:, 0]) < .20) & (abs(co[:, 2] - self.z_low) < .016)
        self.y_low = float(co[near, 1].min()) - .0142 - .014          # room for a chest full of air
        self._press_body(1, 1)
        sh = self.head('upperarm_l')
        self.y_top = sh.y - .006
        lo, hi = sh.z + .3, sh.z + .75
        for _ in range(12):
            mid = (lo + hi) / 2
            self._press_body(1, 1)
            self._press_hand('l', 1, Vector((0, self.y_top, mid)), 1)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            lo, hi = (mid, hi) if math.degrees((u.tail - u.head).angle(l.tail - l.head)) > 8 else (lo, mid)
        self.z_top = lo
        self.brow = self.head('head').z + .13

    def _press_body(self, k, up, face=0.0):
        """Three postures, mixed. Rack: the bar lies on the shoulders, chest up. face: hips lead forward, chest and head go
        back and let the bar pass. k: hips under the shoulders again, chest and head have come through below the bar.
        up: the shoulders push the bar the last bit. The eyes stay about level throughout."""
        self.reset()
        f, r = face * (1 - k), (1 - face) * (1 - k)
        mix = lambda rack, passing, top: rack * r + passing * f + top * k
        hip = self.legs(4, mix(-3, -4.5, -2), .160, 14)
        self.trunk(hip + Y * mix(-.030, -.042, .004), mix(-4.5, -6.8, 2.0))
        self.turn('spine_02', X, mix(-1.8, -2.4, .5))
        self.turn('spine_03', X, mix(-2.4, -3.3, .8))
        self.turn('neck_01', X, mix(-4, -7, 5))
        self.turn('head', X, mix(9.5, 16.2, -4))
        self.feet((.160, 0), 14)
        self.shrug(up=3 + 21 * up)

    def _press_hand(self, s, sx, at, p):
        hand, up = at + X * sx * self.PRESS_GRIP, Vector((0, .12 * (1 - p), 1))
        self.hold(s, hand, X * -sx, up, self.under(s, hand, up), .45)

    def pose_press(self, p):
        z = self.z_low + (self.z_top - self.z_low) * p
        past = soft((z - self.brow + .06) / (self.z_top - self.brow))      # over the forehead: body and bar come together
        self._press_body(past, soft((p - .30) / .70), soft(p / .34))
        at = Vector((0, self.y_low + (self.y_top - self.y_low) * past, z))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._press_hand(s, sx, at, p)
        update()

    # --- bent-over barbell row ----------------------------------------------------------------------

    ROW_GRIP, ROW_LEAN = .315, 66   # half the grip, just wider than the knees; trunk from vertical

    def build_row(self):
        self.barbell()
        self._row_body(0)
        self.bar_y = self.MIDFOOT - .065
        sh, r = self.head('upperarm_l'), self.reach('l')
        self.z_low = sh.z - math.sqrt(r * r - (self.bar_y - sh.y) ** 2 - (self.ROW_GRIP - sh.x) ** 2)
        self._row_body(1)
        co = self.torso()
        under = (abs(co[:, 0]) < .15) & (abs(co[:, 1] - self.bar_y) < .03) & (co[:, 2] > self.z_low + .1)
        self.z_top = float(co[under, 2].min()) - .0142 - .003

    def _row_body(self, p):
        self.reset()
        self.trunk(self.legs(3, 26, .150, 12), self.ROW_LEAN)
        self.turn('neck_01', X, -7)
        self.turn('head', X, -9)
        self.feet((.150, 0), 12)
        self.shrug(back=-5 + 21 * p, lean=self.ROW_LEAN)

    def pose_row(self, p):
        self._row_body(p)
        at = Vector((0, self.bar_y, self.z_low + (self.z_top - self.z_low) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._hang(s, sx, at, self.ROW_GRIP, Vector((sx * (.35 + .25 * p), .55 - .10 * p, .75)))
        update()

    # From the floor: first the knees open and the trunk keeps its lean, past the knees the hips come through.
    PULL = [(80, 73.9, 10), (58, 74, 9), (39, 72.5, 9), (25, 67.5, 10), (20.5, 56, 20), (17, 39, 15), (11, 21, 9), (4, 5, 7)]

    # --- deadlift -----------------------------------------------------------------------------------

    def build_deadlift(self):
        self.barbell()
        self._straight(self.PULL, self.HANG_GRIP)

    def pose_deadlift(self, p):
        self.pose_rdl(p)

    # --- barbell hip thrust -------------------------------------------------------------------------

    THRUST = (-50, -87)             # the trunk at the bottom and level at the top

    def build_thrust(self):
        bar = self.barbell(.170, .120)                              # smaller plates leave the hips in sight
        self.rod('Bar pad', (-.21, 0, 0), (.21, 0, 0), .046, 'rubber', bar, bevel=.01)
        self._thrust_bench()

    def _thrust_shape(self):
        """Where the back meets the edge of the bench, how high that is, and where the feet stand."""
        self.reset()
        co = self.torso()
        at = lambda z, side: float(side(co[(abs(co[:, 0]) < .12) & (abs(co[:, 2] - z) < .02), 1]))
        self.blade = Vector((0, at(1.27, np.max), 1.27))            # the lower end of the shoulder blades
        self.crease = Vector((0, at(.965, np.min) - .046, .965))
        b = self.rig.data.bones
        # As high as it takes for level hips over upright shins.
        self.pad_top = b['calf_l'].length + b['foot_l'].head_local.z - (self.blade.y - self.hip0.y) - .004
        self.edge = Vector((0, .30, self.pad_top))
        r = Matrix.Rotation(rad(self.THRUST[1]), 3, 'X')
        self.heels = (self.edge + r @ (self.hip0 - self.blade)).y - b['thigh_l'].length + .02

    def _thrust_bench(self):
        self._thrust_shape()
        self.box('Bench pad', (1.10, .30, .075), (0, self.edge.y + .115, self.pad_top - .0375), 'pad', bevel=.026)
        self.box('Rail', (.94, .06, .05), (0, self.edge.y + .115, self.pad_top - .10), 'frame', bevel=.008)
        for sx in (-1, 1):
            self.box(f'Post {sx}', (.06, .06, self.pad_top - .10), (sx * .40, self.edge.y + .115, (self.pad_top - .10) / 2), 'frame', bevel=.008)
            self.box(f'Foot {sx}', (.07, .40, .05), (sx * .40, self.edge.y + .115, .025), 'frame', bevel=.01)

    def _thrust_body(self, p, slide=0.0):
        self.reset()
        lean = self.THRUST[0] + (self.THRUST[1] - self.THRUST[0]) * p
        r = Matrix.Rotation(rad(lean), 3, 'X')
        hip = self.edge + r @ (self.hip0 - self.blade) + Y * slide
        self.trunk(hip, lean)
        co = self.torso()
        on = (abs(co[:, 0]) < .20) & (abs(co[:, 1] - self.edge.y - .06) < .08)
        self.trunk(hip + Z * (self.pad_top - .006 - float(co[on, 2].min())), lean)     # the back rolls on the pad, it does not sink in
        self.turn('neck_01', X, 10 + 6 * p)                         # chin down, eyes forward
        self.turn('head', X, 8 + 6 * p)
        self.feet((.155, self.heels), 12, .8)

    def pose_thrust(self, p):
        self._thrust_body(p)
        at = self._on_hips(.046)
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * .34, X * -sx, Vector((0, -1, -.35)), Vector((sx * 1, .3, -.35)), .5)

    def _on_hips(self, r):
        """Where a padded bar of radius r comes to rest in the crease of the hips."""
        co = self.torso()
        co = co[(abs(co[:, 0]) < .21) & (co[:, 2] > self.head('thigh_l').z - .02)]
        y0 = self.head('thigh_l').y
        best = None
        for y in np.linspace(y0 - .05, y0 + .05, 21):
            d = r * r - (co[:, 1] - y) ** 2
            z = float((co[d > 0, 2] + np.sqrt(d[d > 0])).max())
            cost = z + .4 * abs(y - y0 + .015)                      # a small pull to the middle
            best = min(best or (cost, y, z), (cost, y, z))
        return Vector((0, best[1], best[2] - .006))                 # the pad gives a little
