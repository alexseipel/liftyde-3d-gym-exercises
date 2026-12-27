# SPDX-License-Identifier: GPL-3.0-or-later
"""The Smith machine: a barbell that runs on two rails."""

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, rad, soft

EXERCISES = {
    'smithbench': dict(id='smith-machine-bench-press', name='Bench press', equipment='Smith machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=44, el=15, at=(0, .14, .92), dist=11.0, lens=92),
    'smithincline': dict(id='smith-machine-incline-bench-press', name='Incline bench press', equipment='Smith machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=48, el=14, at=(0, .12, .95), dist=11.0, lens=92),
    'smithdecline': dict(id='smith-machine-decline-bench-press', name='Decline bench press', equipment='Smith machine', working=['chest'], helping=['front delts', 'triceps'],
        beats=DOWN_FIRST, az=36, el=15, at=(0, .06, .94), dist=12.0, lens=92),
    'smithpress': dict(id='smith-machine-overhead-press', name='Overhead press', equipment='Smith machine', working=['front delts'], helping=['side delts', 'triceps'],
        beats=UP_FIRST, az=34, el=10, at=(0, .08, 1.0), dist=11.8, lens=88),
    'smithshrug': dict(id='smith-machine-shrug', name='Shrug', equipment='Smith machine', working=['traps'], helping=['forearms'],
        beats=UP_FIRST, az=150, el=9, at=(0, 0, 1.0), dist=11.4, lens=90),
    'smithsquat': dict(id='smith-machine-squat', name='Squat', equipment='Smith machine', working=['quads', 'glutes'], helping=['inner thighs', 'lower back'],
        beats=DOWN_FIRST, az=50, el=10, at=(0, .02, .98), dist=11.0, lens=90),
    'smithsplit': dict(id='smith-machine-split-squat', name='Split squat', equipment='Smith machine', working=['quads', 'glutes'], helping=['inner thighs'],
        beats=DOWN_FIRST, az=60, el=10, at=(0, .28, .98), dist=11.4, lens=90),
    'smithrdl': dict(id='smith-machine-romanian-deadlift', name='Romanian deadlift', equipment='Smith machine', working=['hamstrings', 'glutes'], helping=['lower back'],
        beats=DOWN_FIRST, az=148, el=10, at=(0, .06, .98), dist=12.0, lens=95),
    'smiththrust': dict(id='smith-machine-hip-thrust', name='Hip thrust', equipment='Smith machine', working=['glutes'], helping=['hamstrings', 'quads'],
        beats=UP_FIRST, az=30, el=15, at=(0, .02, .94), dist=12.2, lens=92),
    'smithcalf': dict(id='smith-machine-calf-raise', name='Calf raise', equipment='Smith machine', working=['calves'], helping=[],
        beats=UP_FIRST, az=142, el=8, at=(0, 0, 1.04), dist=11.8, lens=92),
}


class Smith:
    # --- used by several of the following --------------------------------------------------------------

    def smith(self, y, front=-.62, back=.62, disc=.225):
        """A bar that can only go straight up and down at `y`, on two guide rods."""
        t, x = 2.08, .620
        for sx in (-1, 1):
            self.box(f'Smith skid {sx}', (.07, back - front, .05), (sx * x, y + (front + back) / 2, .025), 'frame', bevel=.01)
            self.box(f'Smith post {sx}', (.06, .07, t), (sx * x, y + .150, t / 2), 'frame', bevel=.008)
            self.rod(f'Guide {sx}', (sx * x, y, .05), (sx * x, y, t - .02), .0135, 'steel')
            for z in (.075, t - .035):
                self.box(f'Guide end {sx}{z}', (.05, .19, .05), (sx * x, y + .065, z), 'frame', bevel=.008)
        self.box('Smith top', (2 * x, .06, .06), (0, y + .150, t - .035), 'frame', bevel=.01)
        self.box('Smith tie', (2 * x, .06, .05), (0, y + back - .05, .026), 'frame', bevel=.01)
        bar = self.empty('bar')
        self.rod('Bar', (-.655, 0, 0), (.655, 0, 0), .0142, 'steel', bar)
        for sx in (-1, 1):
            self.rod(f'Slide {sx}', (sx * x, 0, -.055), (sx * x, 0, .055), .029, 'steel', bar, bevel=.004)
            self.rod(f'Sleeve {sx}', (sx * .655, 0, 0), (sx * .90, 0, 0), .025, 'steel', bar, bevel=.002)
            self.rod(f'Collar {sx}', (sx * .660, 0, 0), (sx * .690, 0, 0), .037, 'steel', bar, bevel=.004)
            self.rubber_disc(f'Plate {sx}', sx * .692, sx * .757, disc, bar)
            self.rod(f'Clip {sx}', (sx * .760, 0, 0), (sx * .789, 0, 0), .036, 'accent', bar, bevel=.004)

    # --- bench press -----------------------------------------------------------------------------------

    def build_smithbench(self):
        self.BENCH, self.seat = 0, .550
        self._bench_body()
        y = self.head('upperarm_l').y - .135                        # over the middle of the chest, all the way
        co = self.torso()
        self.pad_top = float(co[(abs(co[:, 0]) < .13) & (co[:, 1] > -.10), 2].min()) + .006
        self.flat_bench(0, -.20, self.head('head').y + .24, self.pad_top)
        self._press_line(self._bench_body, y, y)
        self.smith(y, -.72, .52)

    def pose_smithbench(self, p):
        self._bench_body()
        self._press_bar(p)

    # --- incline bench press ---------------------------------------------------------------------------

    def build_smithincline(self):
        self.BENCH = 30
        self._incline_bench()
        self._incline_press_body()
        sh = self.head('upperarm_l')
        y = sh.y - .085                                             # over the upper chest
        self._press_line(self._incline_press_body, y, y, sh.z - .05)
        self.smith(y, -.80, .55)

    def pose_smithincline(self, p):
        self._incline_press_body()
        self._press_bar(p)

    # --- decline bench press ---------------------------------------------------------------------------

    def build_smithdecline(self):
        self._decline_bench()
        self._decline_body()
        y = self.head('upperarm_l').y - .115                        # over the lower chest, all the way
        self._press_line(self._decline_body, y, y)
        self.smith(y, -.95, .62)

    def pose_smithdecline(self, p):
        self._decline_body()
        self._press_bar(p)

    # --- overhead press --------------------------------------------------------------------------------

    def build_smithpress(self):
        self.BENCH = 84
        self._incline_bench()
        chin = self.head('head').z + .015
        self.bar_y = min(self._seat_front(z) for z in (chin, chin + .06, chin + .10)) - .0142 - .016
        self.smith(self.bar_y, -.50, .98)
        self.z_low, self.z_top = chin, self._seat_top(self.bar_y)

    def pose_smithpress(self, p):
        self._seat_body()
        self.shrug(up=2 + 18 * soft((p - .30) / .70), lean=self.BENCH - 90)
        at = Vector((0, self.bar_y, self.z_low + (self.z_top - self.z_low) * p))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self._press_hand(s, sx, at, p)

    # --- shrug -----------------------------------------------------------------------------------------

    def build_smithshrug(self):
        self.shrug_y = 0
        high = [self._shrug_body(p) for p in (0, 1)]
        co = self.torso()
        front = (abs(co[:, 0]) < .30) & (co[:, 2] > high[0] - .03) & (co[:, 2] < high[1] + .03)
        self.shrug_y = float(co[front, 1].min()) - .0142 - .005
        self.smith(self.shrug_y, -.50, .70)

    def pose_smithshrug(self, p):
        self.pose_barshrug(p)

    # --- squat -----------------------------------------------------------------------------------------

    def build_smithsquat(self):
        self.build_squat_rest()
        self.MIDFOOT = .100                                         # the feet stand a little ahead of the bar
        self.SQUAT_BENT, self.STANCE, self.TOE = (19, 91), .175, 16
        self.UPRIGHT = (-3, 9)
        self.smith(self.MIDFOOT, -.62, .62)

    def pose_smithsquat(self, p):
        self._bar_on_back(*self._squat_body(p))

    # --- split squat -----------------------------------------------------------------------------------

    def build_smithsplit(self):
        self._shoe_side()
        self.build_squat_rest()
        r = Matrix.Rotation(rad(4), 3, 'X')
        self.smith(self.SPLIT + self.LUNGE[0] + (r @ (self.bar_rest - self.hip0)).y, -.62, .80)

    def pose_smithsplit(self, p):
        self.reset()
        front, back, y, z, tip = self._split_stance(p)
        self._staggered(front, back, y, z, 4, tip)                  # the trunk keeps its lean, so the bar goes straight down
        self._carry_bar()

    # --- romanian deadlift -----------------------------------------------------------------------------

    def build_smithrdl(self):
        self.smith(self.BAR_LINE, -.62, .62)
        self._straight(self.HINGE, self.HANG_GRIP)

    def pose_smithrdl(self, p):
        self.pose_rdl(p)

    # --- hip thrust ------------------------------------------------------------------------------------

    def _crease(self, y, r):
        """How high a padded bar of radius r lies on the hips when its middle is at y."""
        co = self.torso()
        co = co[(abs(co[:, 0]) < .21) & (co[:, 2] > self.head('thigh_l').z - .02)]
        d = r * r - (co[:, 1] - y) ** 2
        return float((co[d > 0, 2] + np.sqrt(d[d > 0])).max()) - .006

    def build_smiththrust(self):
        self._thrust_bench()
        self.lift_way = []
        for i in range(7):                                          # where the crease of the hips would go by itself
            self._thrust_body(i / 6)
            self.lift_way.append(self._on_hips(.046).y)
        self.line = self.lift_way[-1] * .65 + self.lift_way[0] * .35
        self.smith(self.line, -.62, .74, .170)
        self.rod('Bar pad', (-.21, 0, 0), (.21, 0, 0), .046, 'rubber', self.moving['bar'], bevel=.01)

    def pose_smiththrust(self, p):
        """The bar only goes straight up, so the back slides a little on the bench and the pad rolls a little on the hips."""
        self._thrust_body(p, .60 * (self.line - float(np.interp(p, np.linspace(0, 1, 7), self.lift_way))))
        at = Vector((0, self.line, self._crease(self.line, .046)))
        self.moving['bar'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * .34, X * -sx, Vector((0, -1, -.35)), Vector((sx * 1, .3, -.35)), .5)

    # --- calf raise ------------------------------------------------------------------------------------

    def build_smithcalf(self):
        self.build_squat_rest()
        self._step()
        self._calf_body(0)
        hip, r = (self.head('thigh_l') + self.head('thigh_r')) / 2, Matrix.Rotation(rad(2), 3, 'X')
        self.smith((hip + r @ (self.bar_rest - self.hip0)).y, -.62, .62)

    def pose_smithcalf(self, p):
        self._calf_body(-15 + 54 * p)
        self._carry_bar()
