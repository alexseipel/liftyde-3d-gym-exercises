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
    'inclinebar': dict(id='barbell-incline-bench-press', name='Incline bench press', equipment='Barbell', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=42, el=16, at=(0, .1, .76), dist=9.8, lens=94),
    'closegrip': dict(id='barbell-close-grip-bench-press', name='Close-grip bench press', equipment='Barbell', working=['triceps'], helping=['chest', 'front delts'],
        beats=DOWN_FIRST, az=52, el=18, at=(0, .16, .66), dist=9.6, lens=94),
    'decline': dict(id='barbell-decline-bench-press', name='Decline bench press', equipment='Barbell', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=46, el=17, at=(0, .1, .66), dist=9.8, lens=92),
    'frontsquat': dict(id='barbell-front-squat', name='Front squat', equipment='Barbell', working=['quads'], helping=['glutes', 'abs'],
        beats=DOWN_FIRST, az=50, el=9, at=(0, -.05, .86), dist=8.6, lens=95),
    'sumo': dict(id='barbell-sumo-deadlift', name='Sumo deadlift', equipment='Barbell', working=['glutes'], helping=['inner thighs', 'hamstrings', 'quads', 'lower back'],
        beats=UP_FIRST, az=149, el=9, at=(0, -.06, .84), dist=9.2, lens=95),
    'trapbar': dict(id='trap-bar-deadlift', name='Trap bar deadlift', equipment='Trap bar', working=['quads', 'glutes'], helping=['lower back', 'hamstrings', 'inner thighs', 'traps', 'forearms'],
        beats=UP_FIRST, az=60, el=12, at=(0, -.04, .84), dist=9.2, lens=95),
    'goodmorning': dict(id='barbell-good-morning', name='Good morning', equipment='Barbell', working=['hamstrings', 'lower back'], helping=['glutes', 'inner thighs'],
        beats=DOWN_FIRST, az=118, el=10, at=(0, .02, .86), dist=9.2, lens=95),
    'pendlay': dict(id='barbell-pendlay-row', name='Pendlay row', equipment='Barbell', working=['lats', 'upper back'], helping=['biceps', 'rear delts', 'lower back'],
        beats=UP_FIRST, az=128, el=20, at=(0, -.12, .62), dist=8.6, lens=95),
    'tbarrow': dict(id='t-bar-row', name='T-bar row', equipment='Barbell', working=['lats', 'upper back'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=118, el=15, at=(0, .1, .72), dist=9.8, lens=90),
    'uprightrow': dict(id='barbell-upright-row', name='Upright row', equipment='Barbell', working=['side delts', 'traps'], helping=['front delts', 'biceps'],
        beats=UP_FIRST, az=34, el=7, at=(0, -.05, .98), dist=9.2, lens=95),
    'barcurl': dict(id='barbell-curl', name='Biceps curl', equipment='Barbell', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=36, el=7, at=(0, -.05, .92), dist=9.4, lens=95),
    'ezcurl': dict(id='ez-bar-curl', name='Biceps curl', equipment='EZ bar', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=36, el=7, at=(0, -.05, .92), dist=8.6, lens=95),
    'preacher': dict(id='barbell-preacher-curl', name='Preacher curl', equipment='Barbell', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=58, el=13, at=(0, -.14, .74), dist=9.0, lens=92),
    'skullcrusher': dict(id='barbell-skullcrusher', name='Skullcrusher', equipment='Barbell', working=['triceps'], helping=[],
        beats=DOWN_FIRST, az=62, el=14, at=(0, .18, .66), dist=9.4, lens=94),
}


class Barbell:
    # --- back squat ---------------------------------------------------------------------------------

    STANCE, TOE = .185, 20          # ankle half width (hips-to-shoulders wide), toes turned out
    BAR_GRIP, ELBOW, WRIST = .325, (0, .12), .65  # hands just outside the shoulders, elbows pointing down
    MIDFOOT = -.076                 # from the ankle joint, half way along the shoe
    UPRIGHT = (8, -5)               # shin and thigh at the top, degrees from vertical
    SQUAT_BENT = (32, 93)           # and at the bottom

    balance = None                  # the point that stays over the middle of the foot, if it is not the load itself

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
        arm = (self.balance or self.bar_rest) - self.hip0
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

    # --- used by several of the following --------------------------------------------------------------

    def ball(self, name, at, r, mat, parent=None):
        """Closes the corner between two rods."""
        def build(bm):                                              # by hand: Blender's own sphere lists its faces in another order every time
            n, m = 16, 10
            rows = [[bm.verts.new(Vector(at) + r * Vector((math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n),
                                                           math.cos(math.pi * j / m)))) for i in range(n)] for j in range(1, m)]
            top, low = bm.verts.new(Vector(at) + Z * r), bm.verts.new(Vector(at) - Z * r)
            for i in range(n):
                k = (i + 1) % n
                bm.faces.new((top, rows[0][i], rows[0][k]))
                bm.faces.new((low, rows[-1][k], rows[-1][i]))
                for a, b in zip(rows, rows[1:]):
                    bm.faces.new((a[i], b[i], b[k], a[k]))
        return self.part(name, mat, parent, build)

    def _curl_arms(self, flex, half, tilt=0.0, ahead=.13):
        """Elbows at the sides, forearms `flex` degrees up from hanging. `tilt` turns the thumbs up by that much."""
        q = rad(flex)
        thumb = Vector((0, -math.cos(q), math.sin(q)))
        for s, sx in (('l', 1), ('r', -1)):
            axis = X * sx * math.cos(rad(tilt)) + thumb * math.sin(rad(tilt))
            at = self.arm_to(s, half, Vector((sx * .10, -ahead, -1)), Vector((0, -math.sin(q), -math.cos(q))), axis)
        return Vector((0, at.y, at.z)), thumb

    # --- incline bench press ---------------------------------------------------------------------------

    def build_inclinebar(self):
        self.BENCH = 30
        self.barbell()
        self._incline_bench()
        self._incline_press_body()
        co = self.torso()
        sh = self.head('upperarm_l')
        g = rad(self.BENCH)
        self.y_top, self.y_low = sh.y - .010, sh.y - .105 * math.cos(g)       # to the upper chest, below the collarbones
        spot = (abs(co[:, 0]) < .12) & (abs(co[:, 1] - self.y_low) < .025) & (co[:, 2] > sh.z - .05)
        self.z_low = float(co[spot, 2].max()) + .0142 + .003
        lo, hi = sh.z + .3, sh.z + .7
        for _ in range(12):
            mid = (lo + hi) / 2
            self._incline_press_body()
            self._bench_hand('l', 1, Vector((0, self.y_top, mid)), 0)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            lo, hi = (mid, hi) if math.degrees((u.tail - u.head).angle(l.tail - l.head)) > 9 else (lo, mid)
        self.z_top = lo
        hooks = self.y_top + .19
        for sx in (-1, 1):
            h = self.z_top - .06
            self.box(f'Upright {sx}', (.05, .06, h), (sx * .535, hooks + .035, h / 2), 'frame', bevel=.008)
            self.box(f'Hook {sx}', (.05, .085, .022), (sx * .535, hooks - .02, h - .05), 'accent', bevel=.005)
            self.box(f'Hook lip {sx}', (.05, .018, .05), (sx * .535, hooks - .062, h - .035), 'accent', bevel=.005)
            self.box(f'Upright foot {sx}', (.07, .62, .05), (sx * .535, hooks + .02, .025), 'frame', bevel=.01)
        self.box('Upright cross', (1.02, .06, .05), (0, hooks + .22, .026), 'frame', bevel=.01)

    def _incline_press_body(self):
        self._incline_body()
        if not self.fit['blades']:
            self.shrug(back=10, lean=-(90 - self.BENCH))

    def pose_inclinebar(self, p):
        self._incline_press_body()
        at = Vector((0, self.y_top + (self.y_low - self.y_top) * p ** 1.5, self.z_top + (self.z_low - self.z_top) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._bench_hand(s, sx, at, p)

    # --- close-grip bench press ------------------------------------------------------------------------

    def build_closegrip(self):
        self.BENCH_GRIP, self.TOUCH, self.BENCH_PATH = .240, .210, .8     # hands as wide as the shoulders, bar to the lower chest
        self.build_bench()

    def pose_closegrip(self, p):
        self.pose_bench(p)

    # --- decline bench press ---------------------------------------------------------------------------

    def _press_height(self, body, y, z):
        """How high the bar goes with nearly straight elbows."""
        lo, hi = z + .3, z + .7
        for _ in range(12):
            mid = (lo + hi) / 2
            body()
            self._bench_hand('l', 1, Vector((0, y, mid)), 0)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            lo, hi = (mid, hi) if math.degrees((u.tail - u.head).angle(l.tail - l.head)) > 9 else (lo, mid)
        return lo

    def _press_line(self, body, y_low, y_top, over=-9.0):
        """Bar from the skin of the chest at y_low up to nearly straight arms at y_top."""
        body()
        co, sh = self.torso(), self.head('upperarm_l')
        spot = (abs(co[:, 0]) < .12) & (abs(co[:, 1] - y_low) < .025) & (co[:, 2] > over)
        self.y_low, self.y_top = y_low, y_top
        self.z_low = float(co[spot, 2].max()) + .0142 + .003
        self.z_top = self._press_height(body, y_top, sh.z)

    def _press_bar(self, p, curve=1.0):
        at = Vector((0, self.y_top + (self.y_low - self.y_top) * p ** curve, self.z_top + (self.z_low - self.z_top) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._bench_hand(s, sx, at, p)

    DECLINE = 15                    # degrees the bench falls toward the head

    def _decline_body(self):
        self.reset()
        self.trunk((0, 0, .640), -(90 + self.DECLINE) - 1.3)
        low, chest, neck, head = self.fit['lie']
        self.turn('spine_01', X, low)
        self.turn('spine_03', X, chest)
        self.turn('neck_01', X, neck)
        self.turn('head', X, head)
        self.shrug(back=10, lean=-(90 + self.DECLINE))
        b = self.rig.data.bones
        a, c = rad(self.DECLINE + 5), rad(58)                       # thighs follow the bench, the shins hang over its end
        for s, sx in (('l', 1), ('r', -1)):
            hip = self.head(f'thigh_{s}')
            knee = hip + Vector((sx * .10, -math.cos(a), math.sin(a))).normalized() * b['thigh_l'].length
            ankle = knee + Vector((0, -math.cos(c), -math.sin(c))) * b['calf_l'].length
            self.leg(s, ankle, Vector((0, -.4, 1)), -16, 6)

    def build_decline(self):
        self.barbell()
        self._decline_bench()
        self._press_line(self._decline_body, self.head('upperarm_l').y - .175, self.head('upperarm_l').y - .045)
        self._hooks()

    def _decline_bench(self):
        self._decline_body()
        co, g = self.torso(), rad(-self.DECLINE)
        u, n = Vector((0, math.cos(g), math.sin(g))), Vector((0, -math.sin(g), math.cos(g)))      # down to the head, and out of the pad
        knee, ankle = self.head('calf_l'), self.head('foot_l')
        lying = (abs(co[:, 0]) < .13) & (co[:, 1] > -.10)
        top = float((co[lying] @ np.array(n)).min()) + .006
        lo, hi = knee.dot(u) + .015, self.head('head').dot(u) + .20
        at = lambda along, off: u * along + n * (top - off)
        self.box('Bench pad', (.29, hi - lo, .075), at((lo + hi) / 2, .0375), 'pad', -self.DECLINE, bevel=.026)
        self.box('Rail', (.06, hi - lo - .16, .05), at((lo + hi) / 2, .100), 'frame', -self.DECLINE, bevel=.008)
        a, b = at(lo + .14, .11), at(hi - .16, .11)
        for i, q in enumerate((a, b)):
            self.box(f'Post {i}', (.06, .06, q.z), (0, q.y, q.z / 2), 'frame', bevel=.008)
            self.box(f'Foot {i}', (.46, .07, .05), (0, q.y, .025), 'frame', bevel=.01)
        self.box('Floor rail', (.06, b.y - a.y, .05), (0, (a.y + b.y) / 2, .025), 'frame', bevel=.008)
        # Two rollers: one under the knees, one in front of the ankles.
        shin = (ankle - knee).normalized()
        out = Vector((0, shin.z, -shin.y))                          # to the front of the shin
        body = co[(co[:, 1] < knee.y + .02)]
        near = abs(body @ np.array(shin) - (ankle - shin * .075).dot(shin)) < .03
        r = .048
        roll = ankle - shin * .075
        roll = Vector((0, roll.y, roll.z)) + out * (float((body[near] @ np.array(out)).max()) - roll.dot(out) + r - .003)
        self.rod('Ankle roller', (-.25, *roll.yz), (.25, *roll.yz), r, 'pad', bevel=.014)
        self.rod('Ankle axle', (-.275, *roll.yz), (.275, *roll.yz), .012, 'steel')
        under = at(lo - .012, .070)
        self.rod('Knee roller', (-.25, *under.yz), (.25, *under.yz), r, 'pad', bevel=.014)
        arm = Vector((0, roll.y, roll.z)) - Vector((0, under.y, under.z))
        self.rod('Roller arm', under, under + arm, .019, 'frame', bevel=.003)
        self.rod('Roller stay', under, at(lo + .16, .10), .022, 'frame', bevel=.003)

    def _hooks(self):
        """Two uprights that hold the bar behind its highest place."""
        hooks = self.y_top + .19
        for sx in (-1, 1):
            h = self.z_top - .06
            self.box(f'Upright {sx}', (.05, .06, h), (sx * .535, hooks + .035, h / 2), 'frame', bevel=.008)
            self.box(f'Hook {sx}', (.05, .085, .022), (sx * .535, hooks - .02, h - .05), 'accent', bevel=.005)
            self.box(f'Hook lip {sx}', (.05, .018, .05), (sx * .535, hooks - .062, h - .035), 'accent', bevel=.005)
            self.box(f'Upright foot {sx}', (.07, .62, .05), (sx * .535, hooks + .02, .025), 'frame', bevel=.01)
        self.box('Upright cross', (1.02, .06, .05), (0, hooks + .22, .026), 'frame', bevel=.01)

    def pose_decline(self, p):
        self._decline_body()
        self._press_bar(p, 1.4)

    # --- front squat -----------------------------------------------------------------------------------

    def build_frontsquat(self):
        self.barbell()
        self.UPRIGHT = (0, 4)
        self.reset()
        co = self.torso()
        # In the hollow between the throat and the front of the raised shoulders.
        z = self.head('clavicle_l').z + .058
        throat = float(co[(abs(co[:, 0]) < .06) & (abs(co[:, 2] - z) < .014), 1].min())
        self.bar_rest = Vector((0, throat - .0142 - .018, z + .018))

    def pose_frontsquat(self, p):
        at, r = self._squat_body(p)
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        self._rack_arms(at, r)

    def _rack_arms(self, at, r):
        """Arms crossed, elbows high in front: the bar rests on both shoulders, the hands lie on it and only keep it there."""
        self.shrug(back=-10, lean=self.lean)
        # The right arm lies over the left one. Its shoulder sinks a little and the other rises, so both carry the bar.
        for s, sx, up, over, elbow, lay in (('l', 1, 1.1, 0, -.40, (-.0162, .0027, .0149, -34, 10, -1)), ('r', -1, -2.1, .034, -.53, (.0181, -.0197, .0259, -36, -13, 2))):
            self.turn(f'clavicle_{s}', r @ Y, -sx * up)
            self.cup(s, at + r @ Vector((-sx * .105, -.004 - over * .3, .030 + over)), r @ Vector((0, .20, -1)), r @ Vector((-sx, .60, .12)),
                     r @ Vector((sx * .5, -1, elbow)), self.loose, lay)

    # --- sumo deadlift ---------------------------------------------------------------------------------

    def build_sumo(self):
        self.HIP_WIDE, self.HIP_TOE = .375, 34                      # feet far outside the shoulders, toes out
        self.HANG_GRIP, self.LEGS_WIDE = .190, .56                  # hands between the legs
        self.PULL = [(94, 60.6, 10), (74, 61.5, 9), (54, 61, 9), (41, 56, 11), (38.5, 43, 15), (37, 29, 12), (35.5, 16, 8), (34, 5, 7)]
        self.MIDFOOT = self.MIDFOOT * math.cos(rad(self.HIP_TOE))
        self.KNEES_OUT, self.BAR_LINE = 8, self.MIDFOOT - .012
        self.build_deadlift()

    def pose_sumo(self, p):
        self.pose_deadlift(p)

    # --- trap bar deadlift -----------------------------------------------------------------------------

    # (knee bend, lean of the trunk, shin forward) from the floor to standing. The load hangs beside the legs, so the knees
    # may come forward and the trunk stays more upright than with a straight bar.
    TRAP = [(80, 61, 14), (62, 55, 12), (44, 43, 10), (27, 28, 7), (13, 13, 5), (5, 4, 4)]
    TRAP_LINE = -.058               # the load hangs here, a little behind the middle of the foot, next to the legs
    TRAP_GRIP, TRAP_HIGH, TRAP_DISC = .300, .095, .225              # half the grip, how far the handles stand above the plates' middle

    def build_trapbar(self):
        bar = self.empty('bar')
        self._hex_bar(bar)
        self._trap_way()

    def _trap_way(self):
        """From the floor to standing, in even steps."""
        ways, fine = np.array(self.TRAP, float), np.linspace(0, 1, 31)
        lo, hi = 60.0, 125.0
        for _ in range(16):                                         # knees bent as far as the handles on the floor ask for
            ways[0, 0] = (lo + hi) / 2
            lo, hi = (ways[0, 0], hi) if self._beside(*ways[0]).z > self.TRAP_DISC + self.TRAP_HIGH + .0005 else (lo, ways[0, 0])
        knee, lean, shin = (rounded(fine, np.linspace(0, 1, len(ways)), ways[:, i]) for i in range(3))
        high = np.array([self._beside(*v).z for v in zip(knee, lean, shin)])
        way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(high), .35 * np.diff(np.radians(lean))))])
        self.trap = lambda p: [float(np.interp(p * way[-1], way, v)) for v in (knee, lean, shin)]

    def _beside(self, knee, lean, shin):
        """Stand like this and say where the handles hang."""
        self.reset()
        self.trunk(self.legs(shin, knee - shin, .140, 9), lean)
        self.turn('neck_01', X, -.16 * lean)
        self.turn('head', X, -.22 * lean)
        self.feet((.140, 0), 9)
        self.shrug(back=4, lean=lean)
        sh, r = self.head('upperarm_l'), self.reach('l')
        return Vector((0, self.TRAP_LINE, sh.z - math.sqrt(r * r - (self.TRAP_LINE - sh.y) ** 2 - (self.TRAP_GRIP - sh.x) ** 2)))

    def pose_trapbar(self, p):
        at = self._beside(*self.trap(p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * self.TRAP_GRIP, -Y, -Z, Vector((sx * .6, 1, .1)), 1.0)

    def _hex_bar(self, bar):
        """A frame with six corners around the lifter, handles raised above it, its middle at the hands."""
        low, r = -self.TRAP_HIGH, .0160
        ring = [Vector((.225, -.330, low)), Vector((.485, 0, low)), Vector((.225, .330, low)), Vector((-.225, .330, low)), Vector((-.485, 0, low)), Vector((-.225, -.330, low))]
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            self.rod(f'Frame {i}', a, b, r, 'steel', bar)
            self.ball(f'Corner {i}', a, r, 'steel', bar)
        x = self.TRAP_GRIP
        y = .330 * (.485 - x) / (.485 - .225)                       # where the slanted sides pass the handles
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.rod(f'Riser {sx}{sy}', (sx * x, sy * y, low), (sx * x, sy * .092, 0), .0130, 'steel', bar, seg=16)
                self.ball(f'Riser top {sx}{sy}', (sx * x, sy * .092, 0), .0145, 'steel', bar)
            self.rod(f'Handle {sx}', (sx * x, -.092, 0), (sx * x, .092, 0), .0145, 'steel', bar)
            self.rod(f'Handle grip {sx}', (sx * x, -.072, 0), (sx * x, .072, 0), .0165, 'rubber', bar, bevel=.002)
            self.rod(f'Sleeve {sx}', (sx * .485, 0, low), (sx * .930, 0, low), .025, 'steel', bar, bevel=.002)
            self.rod(f'Collar {sx}', (sx * .500, 0, low), (sx * .528, 0, low), .037, 'steel', bar, bevel=.004)
        first = len(self.gear)
        for sx in (-1, 1):
            self.rubber_disc(f'Plate {sx}', sx * .530, sx * .595, self.TRAP_DISC, bar)
            self.rubber_disc(f'Small plate {sx}', sx * .598, sx * .628, .150, bar)
            self.rod(f'Clip {sx}', (sx * .631, 0, 0), (sx * .660, 0, 0), .036, 'accent', bar, bevel=.004)
        for o, _ in self.gear[first:]:
            o.location = (0, 0, low)

    # --- good morning ----------------------------------------------------------------------------------

    def _carry_bar(self):
        """The bar goes wherever the trunk takes it."""
        r = self.pb('pelvis').matrix.to_3x3() @ self.pb('pelvis').bone.matrix_local.to_3x3().inverted()
        self._bar_on_back((self.head('thigh_l') + self.head('thigh_r')) / 2 + r @ (self.bar_rest - self.hip0), r)

    # The hips go back just as far as it takes to keep body and bar together over the middle of the foot, a little nearer to the ankles when standing.
    MORNING = (63, 20)              # lean of the trunk and bend of the knees at the bottom
    SHARE = (.55, .29, .16)         # of the weight: bar, trunk with head and arms, legs

    def build_goodmorning(self):
        self.build_squat()

    def pose_goodmorning(self, p):
        lean, knee = 7 + (self.MORNING[0] - 7) * p, 5 + (self.MORNING[1] - 5) * p
        ahead = lambda up: (Matrix.Rotation(rad(lean), 3, 'X') @ up).y
        bar, trunk, legs = self.SHARE
        back = (self.MIDFOOT + .035 * (1 - p) - bar * ahead(self.bar_rest - self.hip0) - trunk * ahead(Z * .30)) / (bar + trunk + legs / 2)
        lo, hi = -25.0, 25.0
        for _ in range(30):                                         # the shins lean as far as that asks for
            shin = (lo + hi) / 2
            hip = self.legs(shin, knee - shin, .150, 10)
            lo, hi = (shin, hi) if hip.y > back else (lo, shin)
        self.reset()
        self.trunk(hip, lean)
        self.turn('neck_01', X, -.10 * lean)
        self.turn('head', X, -.14 * lean)
        self.feet((.150, 0), 10)
        self._carry_bar()

    # --- pendlay row -----------------------------------------------------------------------------------

    PENDLAY_GRIP, PENDLAY_LEAN, PENDLAY_SHIN = .330, 79, 2
    PENDLAY_LINE = -.034            # the bar goes straight up and down here, from the middle of the foot

    def build_pendlay(self):
        self.barbell()
        lo, hi = 5.0, 80.0
        for _ in range(16):                                         # the hips are as high as it takes to reach the bar on the floor
            self.pendlay_thigh = (lo + hi) / 2
            lo, hi = (lo, self.pendlay_thigh) if self._pendlay_body(0) < .2255 else (self.pendlay_thigh, hi)
        self._pendlay_body(1)
        co, y = self.torso(), self.MIDFOOT + self.PENDLAY_LINE
        under = (abs(co[:, 0]) < .12) & (abs(co[:, 1] - y) < .03) & (co[:, 2] > self.head('upperarm_l').z - .24)
        self.pendlay_z = (.2255, float(co[under, 2].min()) - .0142 - .003)

    def _pendlay_body(self, p):
        """The trunk stays where it is, only shoulder blades and arms move. Returns how high the bar hangs from long arms."""
        lean = self.PENDLAY_LEAN
        self.reset()
        self.trunk(self.legs(self.PENDLAY_SHIN, self.pendlay_thigh, .150, 12), lean)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -10)
        self.feet((.150, 0), 12)
        self.shrug(back=-6 + 23 * p, lean=lean)
        sh, r = self.head('upperarm_l'), self.reach('l')
        return sh.z - math.sqrt(r * r - (self.MIDFOOT + self.PENDLAY_LINE - sh.y) ** 2 - (self.PENDLAY_GRIP - sh.x) ** 2)

    def pose_pendlay(self, p):
        self._pendlay_body(p)
        at = Vector((0, self.MIDFOOT + self.PENDLAY_LINE, self.pendlay_z[0] + (self.pendlay_z[1] - self.pendlay_z[0]) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._hang(s, sx, at, self.PENDLAY_GRIP, Vector((sx * (.40 + .25 * p), .50 - .10 * p, .75)))

    # --- t-bar row -------------------------------------------------------------------------------------

    TBAR_PIVOT, TBAR_HALF = Vector((0, 1.40, .075)), .066

    def _tbar_body(self, p):
        self.reset()
        self.trunk(self.legs(5, 31, .215, 14), self.ROW_LEAN)
        self.turn('neck_01', X, -8)
        self.turn('head', X, -11)
        self.feet((.215, 0), 14)
        self.shrug(back=-8 + 24 * soft(p), lean=self.ROW_LEAN)

    def build_tbarrow(self):
        self.ROW_LEAN = 52
        self._tbar_body(0)
        sh, r = self.head('upperarm_l'), self.reach('l', .992)
        y = sh.y - .040                                             # on its arc the handle comes back toward the stomach
        low = Vector((0, y, sh.z - math.sqrt(r * r - (y - sh.y) ** 2 - (sh.x - self.TBAR_HALF) ** 2)))
        v = low - self.TBAR_PIVOT
        self.tbar_r = v.length
        self._tbar_body(1)
        co = self.torso()
        co = co[(abs(co[:, 0]) < .10) & (co[:, 2] > .80)]
        turn = 0
        while turn < 20:                                            # up until the handle is just under the upper stomach
            way = Matrix.Rotation(rad(-turn - .25), 3, 'X') @ v
            q = co - np.array(self.TBAR_PIVOT)
            along, off = q @ np.array(way.normalized()), q @ np.array(Vector((0, -way.z, way.y)).normalized() * -1)
            if off[abs(along - v.length) < .055].min() < .050:
                break
            turn += .25
        first = math.atan2(v.z, -v.y)
        self.tbar_a = (first, first + rad(turn))
        bar = self.empty('bar')                                     # along -Y from the joint on the floor
        r0 = self.tbar_r
        long = r0 + .54                                             # the plates are ahead of the chest, below the face
        self.rod('Bar', (0, 0, 0), (0, -long + .20, 0), .0142, 'steel', bar)
        self.rod('Sleeve', (0, -long + .20, 0), (0, -long, 0), .025, 'steel', bar, bevel=.002)
        self.rod('Collar', (0, -long + .185, 0), (0, -long + .215, 0), .037, 'steel', bar, bevel=.004)
        first = len(self.gear)
        turn = Matrix.Rotation(rad(90), 4, 'Z')
        for i in range(2):
            self.rubber_disc(f'Plate {i}', .024 + .056 * i, .078 + .056 * i, .140, bar)
        self.rod('Clip', (.137, 0, 0), (.163, 0, 0), .036, 'accent', bar, bevel=.004)
        for o, _ in self.gear[first:]:
            o.matrix_local = Matrix.Translation((0, -long + .185, 0)) @ Matrix.Rotation(rad(-90), 4, 'Z')
        for sx in (-1, 1):
            x = sx * self.TBAR_HALF
            self.rod(f'Grip {sx}', (x, -r0 - .060, 0), (x, -r0 + .060, 0), .0165, 'rubber', bar, bevel=.002)
            for sy in (-1, 1):
                self.rod(f'Grip arm {sx}{sy}', (x, -r0 + sy * .066, 0), (0, -r0 + sy * .040, -.040), .0085, 'steel', bar, seg=12)
                self.rod(f'Grip end {sx}{sy}', (x, -r0 + sy * .056, 0), (x, -r0 + sy * .072, 0), .019, 'steel', bar, bevel=.003)
        self.rod('Grip saddle', (0, -r0 - .045, -.030), (0, -r0 + .045, -.030), .019, 'steel', bar, bevel=.004)
        q = self.TBAR_PIVOT
        self.box('Base', (.34, .34, .022), (0, q.y + .02, .011), 'frame', bevel=.006)
        self.rod('Joint', (0, q.y, .02), (0, q.y, q.z + .022), .030, 'steel', bevel=.004)
        self.rod('Joint sleeve', (0, 0, 0), (0, -.17, 0), .031, 'frame', bar, bevel=.004)

    def pose_tbarrow(self, p):
        self._tbar_body(p)
        a = self.tbar_a[0] + (self.tbar_a[1] - self.tbar_a[0]) * p
        m = Matrix.Translation(self.TBAR_PIVOT) @ Matrix.Rotation(-a, 4, 'X')
        self.moving['bar'].matrix_world = m
        t = m.to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            at = m @ Vector((sx * self.TBAR_HALF, -self.tbar_r, 0))
            pole = Vector((sx * (.55 + .30 * p), .80, .10 + .55 * p))
            self.hold(s, at, t @ -Y, -Z, pole, .9)

    # --- upright row -----------------------------------------------------------------------------------

    UPRIGHT_GRIP = .200             # half the grip, a little narrower than the shoulders

    def build_uprightrow(self):
        self.barbell(.150, 0)
        self._upright_path()

    def _upright_path(self):
        self._upright_body(1)
        co = self.torso()
        z = self.head('upperarm_l').z
        self.upright_y = float(co[(abs(co[:, 0]) < .30) & (co[:, 2] > .72) & (co[:, 2] < z), 1].min()) - .0142 - .008
        lo, hi = z - .40, z + .06
        for _ in range(14):                                         # up until the upper arms are almost level
            mid = (lo + hi) / 2
            self._upright_body(1)
            self._upright_hand('l', 1, mid, 1)
            u = self.pb('upperarm_l')
            lo, hi = (mid, hi) if (u.tail - u.head).normalized().z < -.05 else (lo, mid)
        self._upright_body(0)
        sh, r = self.head('upperarm_l'), self.reach('l', .992)
        low = sh.z - math.sqrt(r * r - (self.upright_y - sh.y) ** 2 - (self.UPRIGHT_GRIP - sh.x) ** 2)
        self.upright_z = (low, lo)

    def _upright_body(self, p):
        self._stand(1)
        self.shrug(up=-3 + 17 * soft(p * 1.1 - .1), back=3)

    def _upright_hand(self, s, sx, z, p):
        self.hold(s, Vector((sx * self.UPRIGHT_GRIP, self.upright_y, z)), X * -sx, -Z, Vector((sx * 1, .45 - .25 * p, .10 + .35 * p)), .9)

    def pose_uprightrow(self, p):
        """The bar goes straight up, the elbows lead."""
        self._upright_body(p)
        z = self.upright_z[0] + (self.upright_z[1] - self.upright_z[0]) * p
        self.moving['bar'].matrix_world = Matrix.Translation((0, self.upright_y, z))
        for s, sx in (('l', 1), ('r', -1)):
            self._upright_hand(s, sx, z, p)

    # --- biceps curl -----------------------------------------------------------------------------------

    def build_barcurl(self):
        self.barbell(.150, 0)

    def pose_barcurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        at, _ = self._curl_arms(26 + 112 * p, .235)
        self.moving['bar'].matrix_world = Matrix.Translation(at)

    # --- biceps curl -----------------------------------------------------------------------------------

    EZ_GRIP, EZ_TILT = .1775, 18    # the hands are on the outer slopes, 18 degrees from level

    def build_ezcurl(self):
        bar = self.empty('bar')
        line = [(0, .017), (.045, .017), (.120, -.022), (.235, .0155), (.275, 0), (.40, 0)]
        for sx in (-1, 1):
            pts = [Vector((sx * x, y, 0)) for x, y in line]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                self.rod(f'Bar {sx}{i}', a, b, .0140, 'steel', bar)
                if i:
                    self.ball(f'Bend {sx}{i}', a, .0140, 'steel', bar)
            self.rod(f'Bar grip {sx}', pts[2].lerp(pts[3], .08), pts[2].lerp(pts[3], .92), .0155, 'rubber', bar, bevel=.002)
            self.rod(f'Sleeve {sx}', (sx * .40, 0, 0), (sx * .60, 0, 0), .025, 'steel', bar, bevel=.002)
            self.rod(f'Collar {sx}', (sx * .388, 0, 0), (sx * .412, 0, 0), .037, 'steel', bar, bevel=.004)
            self.rubber_disc(f'Plate {sx}', sx * .414, sx * .462, .140, bar)
            self.rod(f'Clip {sx}', (sx * .464, 0, 0), (sx * .492, 0, 0), .036, 'accent', bar, bevel=.004)

    def pose_ezcurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        at, thumb = self._curl_arms(27 + 111 * p, self.EZ_GRIP, self.EZ_TILT, .20)
        m = Matrix((X, thumb, X.cross(thumb))).transposed().to_4x4()
        m.translation = at + thumb * .003
        self.moving['bar'].matrix_world = m

    # --- preacher curl ---------------------------------------------------------------------------------

    PREACH, PREACH_GRIP, PREACH_LEAN = 46, .185, 15                 # degrees the pad falls, half the grip, lean of the trunk

    def build_preacher(self):
        self.barbell(.150, 0)
        self._preacher_bench()

    def _preacher_bench(self):
        self._preacher_body()
        self._preacher_arms(.5)
        g = rad(self.PREACH)
        d, n = np.array((0, -math.cos(g), -math.sin(g))), np.array((0, -math.sin(g), math.cos(g)))      # down along the pad, and out of it
        co = positions(self.body)
        group = {v.index for v in self.body.vertex_groups if v.name in ('upperarm_l', 'upperarm_r')}
        arm = np.array([sum(w.weight for w in v.groups if w.group in group) > .6 for v in self.body.data.vertices])[:len(co)]
        sh, el = np.array(self.head('upperarm_l')), np.array(self.head('lowerarm_l'))
        mid = arm & (co @ d > (sh @ d * .45 + el @ d * .55)) & (co @ d < el @ d - .02)
        top = float((co[mid] @ n).min()) + .004                     # the upper arms press into the pad a little
        thick, long = .060, .30
        hi = el @ d + .055 - long                                   # it ends just past the elbows
        body = self.torso()
        body = body[abs(body[:, 0]) < .27]
        while True:                                                 # and starts where the chest leaves room
            box = (body @ d > hi) & (body @ d < hi + long) & (body @ n < top - .004) & (body @ n > top - thick) & (body[:, 2] > .62)
            if not box.any():
                break
            hi, long = hi + .005, long - .005
        at = lambda along, off: Vector((0, *(d * along + n * (top - off))[1:]))
        self.preach_top = at(hi, 0)
        self.box('Arm pad', (.60, long, thick), at(hi + long / 2, thick / 2), 'pad', self.PREACH, bevel=.022)
        self.box('Arm board', (.50, long - .06, .020), at(hi + long / 2, thick + .010), 'frame', self.PREACH, bevel=.006)
        foot = at(hi + long * .55, thick + .03)
        self.box('Arm post', (.07, .07, foot.z - .02), (0, foot.y, (foot.z - .02) / 2 + .03), 'frame', bevel=.008)
        self.seat_pad(-.17, .17, .34)
        self.base(foot.y - .12, .22, (foot.y - .10, .62), (.18, .46))

    def _preacher_body(self):
        self.reset()
        self.trunk((0, 0, .53), self.PREACH_LEAN)
        self.turn('neck_01', X, -4)
        self.turn('head', X, -5)
        self.feet((.25, -.26), 18, .3)
        self.shrug(back=-14, up=5, lean=self.PREACH_LEAN)

    def _preacher_arms(self, p):
        g = rad(self.PREACH)
        q = -g + rad(11 + 119 * p)                                  # how far the forearms point above level
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm_to(s, self.PREACH_GRIP, Vector((sx * .03, -math.cos(g), -math.sin(g))), Vector((0, -math.cos(q), math.sin(q))), X * sx)
        return Vector((0, at.y, at.z))

    def pose_preacher(self, p):
        self._preacher_body()
        self.moving['bar'].matrix_world = Matrix.Translation(self._preacher_arms(p))

    # --- skullcrusher ----------------------------------------------------------------------------------

    def build_skullcrusher(self):
        self.BENCH, self.seat = 0, .550
        self.barbell(.150, 0)
        self._bench_body()
        co = self.torso()
        self.pad_top = float(co[(abs(co[:, 0]) < .13) & (co[:, 1] > -.10), 2].min()) + .006
        self.flat_bench(0, -.20, self.head('head').y + .24, self.pad_top)

    def pose_skullcrusher(self, p):
        self._bench_body()
        tilt = 6 + 14 * p                                           # the elbows stay up, a little toward the head
        bent = tilt + 7 + 106 * p
        lie = lambda a: Vector((0, math.sin(rad(a)), math.cos(rad(a))))
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm_to(s, .200, lie(tilt) + X * sx * .05, lie(bent), X * -sx)
        self.moving['bar'].matrix_world = Matrix.Translation((0, at.y, at.z))
