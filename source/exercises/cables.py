# SPDX-License-Identifier: GPL-3.0-or-later
"""Cable stations. A column is a weight stack with a pulley at any height. The cable runs from there to a rope, a bar or a
handle, and the weights rise by half of what the hands pull out, as on most stations."""
import math

import numpy as np
from mathutils import Matrix, Vector

from scene import DOWN_FIRST, UP_FIRST, X, Y, Z, across, positions, rad, soft, swing, update

EXERCISES = {
    'cablefly': dict(id='cable-fly', name='Fly', equipment='Cable', working=['chest'], helping=['front delts'],
        beats=UP_FIRST, az=40, el=9, at=(0, .05, 1.00), dist=9.6, lens=80),
    'facepull': dict(id='cable-face-pull', name='Face pull', equipment='Cable', working=['rear delts'], helping=['upper back', 'side delts'],
        beats=UP_FIRST, az=128, el=9, at=(0, -.50, 1.02), dist=9.6, lens=85),
    'pulldown': dict(id='lat-pulldown', name='Lat pulldown', equipment='Cable', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=146, el=12, at=(0, -.22, 1.17), dist=11, lens=92),
    'seatedrow': dict(id='seated-cable-row', name='Seated row', equipment='Cable', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=124, el=15, at=(0, -.60, .80), dist=9.6, lens=85),
    'pushdown': dict(id='triceps-pushdown', name='Triceps pushdown', equipment='Cable', working=['triceps'], helping=[],
        beats=UP_FIRST, az=106, el=7, at=(0, -.30, 1.02), dist=9.4, lens=88),
    'cablelateral': dict(id='cable-lateral-raise', name='Lateral raise', equipment='Cable', working=['side delts'], helping=['front delts'],
        beats=UP_FIRST, az=32, el=8, at=(0, -.05, 1.0), dist=9.6, lens=80),
    'straightarm': dict(id='straight-arm-pulldown', name='Straight-arm pulldown', equipment='Cable', working=['lats'], helping=[],
        beats=UP_FIRST, az=112, el=8, at=(0, -.4, 1.05), dist=9.8, lens=85),
    'cablecurl': dict(id='cable-curl', name='Biceps curl', equipment='Cable', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=60, el=8, at=(0, -.35, 1.0), dist=9.4, lens=88),
    'overheadtri': dict(id='cable-overhead-triceps-extension', name='Overhead triceps extension', equipment='Cable', working=['triceps'], helping=[],
        beats=UP_FIRST, az=66, el=7, at=(0, .25, 1.05), dist=9.6, lens=85),
    'cablecrunch': dict(id='cable-crunch', name='Crunch', equipment='Cable', working=['abs'], helping=['obliques'],
        beats=UP_FIRST, az=72, el=10, at=(0, -.15, 1.0), dist=9.6, lens=85),
    'closepulldown': dict(id='close-grip-lat-pulldown', name='Close-grip lat pulldown', equipment='Cable', working=['lats'], helping=['biceps'],
        beats=UP_FIRST, az=140, el=12, at=(0, -.22, 1.17), dist=11, lens=92),
    'underpulldown': dict(id='reverse-grip-lat-pulldown', name='Reverse-grip lat pulldown', equipment='Cable', working=['lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=146, el=12, at=(0, -.22, 1.17), dist=11, lens=92),
    'onepulldown': dict(id='single-arm-lat-pulldown', name='Single-arm lat pulldown', equipment='Cable', working=['lats'], helping=['biceps', 'rear delts', 'upper back'],
        beats=UP_FIRST, az=140, el=11, at=(0, -.22, 1.17), dist=11, lens=92),
    'onecablerow': dict(id='single-arm-cable-row', name='Single-arm row', equipment='Cable', working=['upper back', 'lats'], helping=['biceps', 'rear delts'],
        beats=UP_FIRST, az=126, el=14, at=(0, -.6, .8), dist=9.6, lens=85),
    'onecablelateral': dict(id='cable-single-arm-lateral-raise', name='Single-arm lateral raise', equipment='Cable', working=['side delts'], helping=['front delts'],
        beats=UP_FIRST, az=26, el=8, at=(-.1, -.05, .98), dist=9.4, lens=88),
    'cablefrontraise': dict(id='cable-front-raise', name='Front raise', equipment='Cable', working=['front delts'], helping=[],
        beats=UP_FIRST, az=52, el=8, at=(0, 0, .92), dist=9.8, lens=90),
    'cableuprightrow': dict(id='cable-upright-row', name='Upright row', equipment='Cable', working=['side delts', 'traps'], helping=['front delts', 'biceps'],
        beats=UP_FIRST, az=52, el=8, at=(0, -.24, .92), dist=9.8, lens=90),
    'cablereversefly': dict(id='cable-reverse-fly', name='Reverse fly', equipment='Cable', working=['rear delts'], helping=['upper back'],
        beats=UP_FIRST, az=154, el=9, at=(0, -.3, 1.02), dist=11.6, lens=78),
    'cableyraise': dict(id='cable-y-raise', name='Y raise', equipment='Cable', working=['side delts', 'traps'], helping=['rear delts'],
        beats=UP_FIRST, az=128, el=11, at=(0, -.4, 1.06), dist=12.0, lens=90),
    'cableshrug': dict(id='cable-shrug', name='Shrug', equipment='Cable', working=['traps'], helping=[],
        beats=UP_FIRST, az=138, el=9, at=(0, -.2, .96), dist=10.0, lens=95),
    'cablepress': dict(id='cable-chest-press', name='Chest press', equipment='Cable', working=['chest'], helping=['front delts', 'triceps'],
        beats=UP_FIRST, az=36, el=9, at=(.16, .08, 1.0), dist=10.0, lens=80),
    'inclinecablefly': dict(id='cable-incline-fly', name='Incline fly', equipment='Cable', working=['chest'], helping=['front delts'],
        beats=DOWN_FIRST, az=20, el=13, at=(0, .1, .88), dist=12.8, lens=92),
    'lowfly': dict(id='cable-low-to-high-fly', name='Low-to-high fly', equipment='Cable', working=['chest'], helping=['front delts'],
        beats=UP_FIRST, az=38, el=9, at=(0, .05, .92), dist=10.0, lens=80),
    'highfly': dict(id='cable-high-to-low-fly', name='High-to-low fly', equipment='Cable', working=['chest'], helping=['front delts'],
        beats=UP_FIRST, az=38, el=9, at=(0, .05, 1.06), dist=11.4, lens=80),
    'cablehammer': dict(id='cable-hammer-curl', name='Hammer curl', equipment='Cable', working=['biceps', 'forearms'], helping=[],
        beats=UP_FIRST, az=62, el=8, at=(0, -.35, 1.0), dist=9.4, lens=88),
    'bayesian': dict(id='cable-bayesian-curl', name='Bayesian curl', equipment='Cable', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=58, el=8, at=(.05, .22, .94), dist=9.8, lens=90),
    'onecablecurl': dict(id='cable-single-arm-curl', name='Single-arm curl', equipment='Cable', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=56, el=8, at=(.05, -.3, .96), dist=10.0, lens=92),
    'overheadcurl': dict(id='cable-overhead-curl', name='Overhead curl', equipment='Cable', working=['biceps'], helping=['forearms'],
        beats=UP_FIRST, az=20, el=9, at=(0, 0, 1.06), dist=13.0, lens=92),
    'cablereversecurl': dict(id='cable-reverse-curl', name='Reverse curl', equipment='Cable', working=['biceps', 'forearms'], helping=[],
        beats=UP_FIRST, az=58, el=8, at=(0, -.35, .96), dist=10.0, lens=92),
    'onepushdown': dict(id='single-arm-triceps-pushdown', name='Single-arm triceps pushdown', equipment='Cable', working=['triceps'], helping=[],
        beats=UP_FIRST, az=104, el=7, at=(0, -.3, 1.02), dist=9.4, lens=88),
    'cablekickback': dict(id='cable-triceps-kickback', name='Triceps kickback', equipment='Cable', working=['triceps'], helping=[],
        beats=UP_FIRST, az=106, el=8, at=(0, -.3, .82), dist=10.0, lens=90),
    'cablekick': dict(id='cable-glute-kickback', name='Glute kickback', equipment='Cable', working=['glutes'], helping=['hamstrings'],
        beats=UP_FIRST, az=112, el=8, at=(0, -.1, .9), dist=9.4, lens=90),
    'cableabduct': dict(id='cable-hip-abduction', name='Hip abduction', equipment='Cable', working=['outer hips'], helping=['glutes'],
        beats=UP_FIRST, az=42, el=8, at=(-.18, 0, .88), dist=10.2, lens=90),
    'cableadduct': dict(id='cable-hip-adduction', name='Hip adduction', equipment='Cable', working=['inner thighs'], helping=[],
        beats=UP_FIRST, az=-20, el=8, at=(.18, 0, .88), dist=10.2, lens=90),
    'pullthrough': dict(id='cable-pull-through', name='Pull-through', equipment='Cable', working=['glutes', 'hamstrings'], helping=['lower back'],
        beats=DOWN_FIRST, az=112, el=9, at=(0, .3, .84), dist=10.6, lens=90),
    'pallof': dict(id='pallof-press', name='Pallof press', equipment='Cable', working=['obliques', 'abs'], helping=[],
        beats=[(1.2, 1), (1.0, 1), (1.6, 0), (.4, 0)], az=-56, el=10, at=(.36, -.14, .92), dist=10.8, lens=92),
    'woodchop': dict(id='cable-woodchopper', name='Woodchopper', equipment='Cable', working=['obliques', 'abs'], helping=['front delts'],
        beats=UP_FIRST, az=-22, el=9, at=(.5, -.1, 1.02), dist=12.4, lens=92),
}


class Cables:
    # --- lat pulldown -------------------------------------------------------------------------------

    def build_pulldown(self):
        self.seat = .60
        self._pulldown_body()
        co = positions(self.body)
        butt = (abs(co[:, 0]) < .2) & (abs(co[:, 1]) < .12)
        sz = float(co[butt, 2].min()) + .014
        self.seat_top = sz
        self.box('Seat pad', (.34, .38, .075), (0, -.03, sz - .037), 'pad', bevel=.028)
        self.rod('Seat post', (0, -.04, .05), (0, -.04, sz - .07), .036, 'frame', bevel=.004)
        # Thigh pads sit on the thighs, just behind the knee.
        knee = self.head('calf_l')
        band = (abs(co[:, 1] - (knee.y + .115)) < .03) & (abs(abs(co[:, 0]) - .17) < .06)
        tz = float(co[band, 2].max())
        self.rod('Thigh pad', (-.27, knee.y + .115, tz + .058), (.27, knee.y + .115, tz + .058), .062, 'pad', bevel=.02)
        self.rod('Pad axle', (-.30, knee.y + .115, tz + .058), (.30, knee.y + .115, tz + .058), .012, 'steel')
        self.tower = ty = knee.y - .36
        self.box('Pad post', (.05, .05, tz + .058 - .06), (0, knee.y - .02, (tz + .058) / 2 + .03), 'frame', bevel=.008)
        self.box('Pad arm', (.05, .17, .05), (0, knee.y + .045, tz + .058), 'frame', bevel=.008)
        self.box('Floor rail', (.09, .30 - ty, .06), (0, (.22 + ty) / 2, .03), 'frame', bevel=.01)
        self.box('Floor cross', (.62, .09, .052), (0, .20, .026), 'frame', bevel=.01)
        self.box('Tower foot', (.62, .12, .052), (0, ty, .026), 'frame', bevel=.01)
        self.bar_y = -.215
        self.top = 2.36
        for sx in (-1, 1):
            self.box(f'Tower {sx}', (.05, .07, self.top - .02), (sx * .19, ty, self.top / 2), 'frame', bevel=.008)
            self.rod(f'Guide {sx}', (sx * .085, ty, .06), (sx * .085, ty, self.top - .06), .009, 'steel')
        self.box('Head beam', (.43, .07, .07), (0, ty, self.top), 'frame', bevel=.01)
        self.box('Boom', (.06, self.bar_y - ty + .10, .07), (0, (self.bar_y + ty) / 2 + .03, self.top + .055), 'frame', bevel=.01)
        for i, y in enumerate((self.bar_y + .045, ty + .045)):
            self.rod(f'Pulley {i}', (-.013, y, self.top - .03), (.013, y, self.top - .03), .048, 'rubber', bevel=.004)
            self.box(f'Pulley cheek {i}', (.045, .03, .09), (0, y, self.top + .005), 'steel', bevel=.004)
        stack = self.empty('stack')
        for i in range(12):
            on = i >= 6
            self.box(f'Weight {i}', (.30, .11, .036), (0, ty, .10 + .040 * i), 'rubber', parent=stack if on else None, bevel=.004)
        self.rod('Stack stem', (0, ty, .56), (0, ty, .66), .012, 'steel', stack)
        self.box('Pin', (.012, .05, .012), (0, ty + .075, .10 + .040 * 6), 'accent', parent=stack, bevel=.003)
        bar = self.empty('pull')
        self._pull_bar(bar)
        self.cables = [self.rod('Cable front', (0, 0, 0), (0, 0, 1), .0042, 'cable', seg=12),
                       self.rod('Cable rear', (0, 0, 0), (0, 0, 1), .0042, 'cable', seg=12)]
        self.rod('Cable top', (0, self.bar_y + .045, self.top + .018), (0, ty + .045, self.top + .018), .0042, 'cable', seg=12)
        self._pull_range()

    def _pull_bar(self, bar):
        self.rod('Pull bar', (-.43, 0, 0), (.43, 0, 0), .0145, 'steel', bar)
        for sx in (-1, 1):
            self.rod(f'Bar end {sx}', (sx * .425, 0, .0), (sx * .56, 0, -.075), .0145, 'steel', bar)
            self.rod(f'Bar grip {sx}', (sx * .26, 0, 0), (sx * .42, 0, 0), .0165, 'rubber', bar, bevel=.002)
            self.rod(f'Bar tip {sx}', (sx * .55, 0, -.0695), (sx * .575, 0, -.0833), .0175, 'accent', bar, bevel=.003)
        self.rod('Bar eye', (0, 0, .0), (0, 0, .055), .014, 'steel', bar, bevel=.003)

    def _pull_range(self):
        # The highest point is where the arms are long; the lowest is the upper chest.
        self._pulldown_body(raise_=1)
        lo, hi = 1.5, 2.3
        for _ in range(12):                                         # as high as nearly straight elbows allow
            mid = (lo + hi) / 2
            self._pulldown_body(raise_=1)
            self._pull_hand('l', 1, Vector((0, self.bar_y, mid)), 0)
            u, l = self.pb('upperarm_l'), self.pb('lowerarm_l')
            bent = math.degrees((u.tail - u.head).angle(l.tail - l.head))
            lo, hi = (mid, hi) if bent > 9 else (lo, mid)
        self.z_top = lo
        self._pulldown_body(raise_=0)
        co = positions(self.body)
        self.z_low = self.pb('clavicle_l').head.z + .010
        chest = (abs(co[:, 0]) < .12) & (abs(co[:, 2] - self.z_low) < .03)
        self.y_low = float(co[chest, 1].min()) - .0145 - .012

    def _pulldown_body(self, raise_=0.0):
        self.reset()
        self.trunk((0, 0, self.seat), -self.fit['lean_back'])
        self.turn('spine_03', X, -5 * (1 - raise_))               # chest to the bar
        self.turn('neck_01', X, 5)
        self.turn('head', X, 3 - 6 * raise_)
        self.feet((.20, -.40), 10, .5)
        for s, sx in (('l', 1), ('r', -1)):
            self.turn(f'clavicle_{s}', Y, sx * (6 - 24 * raise_))   # shoulder blades: up at the top, down at the bottom
            self.turn(f'clavicle_{s}', Z, sx * 10 * (1 - raise_))

    def pose_pulldown(self, p):
        self._pulldown_body(raise_=(1 - p) ** 1.3)
        z = self.z_top + (self.z_low - self.z_top) * p
        y = self.bar_y + (self.y_low - self.bar_y) * p ** 1.5
        at = Vector((0, y, z))
        self.moving['pull'].matrix_world = Matrix.Translation(at)
        self.moving['stack'].matrix_world = Matrix.Translation((0, 0, (self.z_top - z)))
        for o, (a, b) in zip(self.cables, ((at + Z * .05, Vector((0, self.bar_y, self.top - .03))),
                                           (Vector((0, self.tower, .66 + self.z_top - z)), Vector((0, self.tower, self.top - .03))))):
            d = b - a
            o.matrix_world = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1)) @ Matrix.Translation((0, 0, -.5))
        for s, sx in (('l', 1), ('r', -1)):
            self._pull_hand(s, sx, at, p)
        update()

    def _pull_hand(self, s, sx, at, p):
        # Elbows start turned out and travel down beside the ribs, under the bar.
        pole = Vector((sx * (.75 - .20 * p), -.35 + .42 * p, -.6 - .25 * p))
        self.hold(s, at + X * sx * self.GRIP, X * -sx, Vector((-sx * .02, -.10, 1)), pole, .75)

    def column(self, k, x, y, face, high, t=1.72):
        """A weight stack with a pulley at height `high` on its front."""
        place = self.tower(k, x, y, face, t)
        first = len(self.gear)
        self.box(f'Rail {k}', (.05, .03, t - .04), (0, .085, t / 2 - .01), 'frame', bevel=.006)
        self.box(f'Carriage {k}', (.085, .06, .13), (0, .092, high), 'steel', bevel=.008)
        self.box(f'Knob {k}', (.03, .03, .03), (.055, .092, high), 'accent', bevel=.008)
        self.rod(f'Pulley {k}', (-.013, .158, high), (.013, .158, high), .040, 'rubber', bevel=.004)
        self.box(f'Cheek {k}', (.040, .07, .030), (0, .135, high), 'steel', bevel=.004)
        self._put(first, place)
        self.columns = getattr(self, 'columns', {})
        self.columns[k] = [place @ Vector((0, .158, high)), self.thread(f'Cable {k}', .0042, 'cable'), None]

    def thread(self, name, r, mat):
        """A straight piece that is stretched between two points in every pose."""
        o = self.rod(name, (0, 0, 0), (0, 0, 1), r, mat, seg=12)
        self.cables.append(o)
        return o

    def stretch(self, o, a, b):
        d = Vector(b) - Vector(a)
        o.matrix_world = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))

    def tow(self, k, end):
        """Run column k's cable to `end` and lift its weights. The first pose is the one at rest."""
        pulley, cable, rest = self.columns[k]
        self.stretch(cable, end, pulley)
        far = (pulley - Vector(end)).length
        if rest is None:
            rest = self.columns[k][2] = far
        self.lift(k, max(far - rest, 0) / 2)

    # --- what the hands hold ------------------------------------------------------------------------

    def rope(self):
        self.strands = {}
        for s in 'lr':
            end = self.empty('rope_' + s)
            self.rod('Rope end ' + s, (-.075, 0, 0), (.055, 0, 0), .0125, 'rubber', end, seg=14)
            self.rod('Rope knob ' + s, (-.100, 0, 0), (-.070, 0, 0), .023, 'rubber', end, seg=20, bevel=.007)
            self.strands[s] = self.thread('Rope ' + s, .0120, 'rubber')
        ring = self.empty('ring')
        self.rod('Ring', (0, 0, -.022), (0, 0, .022), .016, 'steel', ring, seg=16, bevel=.005)

    def pull_rope(self, k, hands, long=.27):
        """hands: side -> (centre of the fist, direction in which the rope leaves it)."""
        pulley = self.columns[k][0]
        mouth = {s: at + Vector(way).normalized() * .055 for s, (at, way) in hands.items()}
        mid = (mouth['l'] + mouth['r']) / 2
        half = (mouth['l'] - mouth['r']).length / 2
        ring = mid + (pulley - mid).normalized() * math.sqrt(max(long * long - half * half, .01))
        for s, (at, way) in hands.items():
            m = Vector(way).to_track_quat('X', 'Z').to_matrix().to_4x4()
            m.translation = at
            self.moving['rope_' + s].matrix_world = m
            self.stretch(self.strands[s], mouth[s], ring)
        m = (pulley - ring).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        m.translation = ring
        self.moving['ring'].matrix_world = m
        self.tow(k, ring)

    def handle(self, s):
        root = self.empty('grip_' + s)
        self.rod('Handle ' + s, (-.062, 0, 0), (.062, 0, 0), .0165, 'rubber', root, bevel=.002)
        for sx in (-1, 1):
            self.rod(f'Handle end {s}{sx}', (sx * .060, 0, 0), (sx * .072, 0, 0), .021, 'steel', root, bevel=.003)
            self.rod(f'Strap {s}{sx}', (sx * .066, 0, .010), (sx * .010, 0, .150), .0060, 'cable', root, seg=10)
        self.rod('Eye ' + s, (0, 0, .138), (0, 0, .165), .013, 'steel', root, seg=14, bevel=.004)

    def pull_handle(self, k, s, at, axis, beside=Vector()):
        """Column k pulls at the handle in hand s. `beside`: how far the forearm pushes the clip out of the straight line."""
        m = across(axis, (self.columns[k][0] - at).normalized() * .16 + beside).to_4x4()
        m.translation = at
        self.moving['grip_' + s].matrix_world = m
        self.tow(k, at + m.to_3x3() @ Z * .16)

    def split_stance(self, front, back, lean, high):
        """One foot ahead of the other, weight between them."""
        self.reset()
        z = self.rig.data.bones['foot_l'].head_local.z
        self.trunk((0, 0, high), lean)
        self.leg('l', Vector((.115, front, z)), Vector((.05, -1, 0)), 0, 5)
        self.leg('r', Vector((-.115, back, z + .072)), Vector((-.05, -1, 0)), 24, 8)

    # --- chest fly ----------------------------------------------------------------------------------

    def build_cablefly(self):
        for k, x in (('l', 1.22), ('r', -1.22)):
            self.column(k, x, .30, 90 if x > 0 else -90, 1.36)
        for s in 'lr':
            self.handle(s)
        self.pose_cablefly(0)

    def pose_cablefly(self, p):
        self.split_stance(-.24, .30, 9, .892)
        self.turn('head', X, -6)
        self.shrug(back=9 - 14 * p, lean=9)
        for s, sx in (('l', 1), ('r', -1)):
            open_, bend = rad(97 - 96 * p), rad(24)                 # the elbow keeps its angle, only the shoulder moves
            flat = lambda a, z: Vector((sx * math.sin(a), -math.cos(a), z)).normalized()
            d, e = flat(open_, -.20 + .03 * p), flat(open_ - bend, -.10 + .06 * p)
            axis = Vector((0, -.25 * (1 - p), 1))
            at = self.arm(s, d, e, axis, False)
            self.pull_handle(s, s, at, (axis - e * axis.dot(e)).normalized(), X * (sx * .040 * p))

    # --- face pull ----------------------------------------------------------------------------------

    def build_facepull(self):
        self.column('m', 0, -1.42, 0, 1.63, 1.86)
        self.rope()
        self.pose_facepull(0)

    def pose_facepull(self, p):
        self._stand(-1)
        self.shrug(back=-8 + 24 * soft(p), up=3)
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            d = swing((-sx * .06, -1, .06), (sx * .96, .16, .02), p)
            e = swing((-sx * .30, -1, .14), (-sx * .58, -.36, .80), soft(p))
            axis = swing((0, .35, .94), (0, .96, .28), p)
            at = self.arm(s, d, e, axis, False)
            hands[s] = (at, -(axis - e * axis.dot(e)).normalized())
        self.pull_rope('m', hands, .35)

    # --- triceps pushdown ---------------------------------------------------------------------------

    def _index_side(self, e):
        """Where the index finger's side of a neutral fist points while the forearm runs along e."""
        return Matrix.Rotation(rad(-90), 3, 'X') @ Vector((0, e.y, e.z)).normalized()

    def build_pushdown(self):
        self.column('m', 0, -.86, 0, 2.00, 2.10)
        self.rope()
        self.pose_pushdown(0)

    def pose_pushdown(self, p):
        self._stand(11)
        self.turn('neck_01', X, -3)
        self.shrug(back=5, lean=11)
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            flex = rad(103 - 96 * p)
            e = Vector((sx * (-.34 + .42 * p), -math.sin(flex), -math.cos(flex)))
            at = self.arm(s, Vector((sx * .10, -.06, -1)), e, self._index_side(e), False)
            hands[s] = (at, self._index_side(e))
        self.pull_rope('m', hands)

    # --- seated row ---------------------------------------------------------------------------------

    def _cable_row_body(self, p):
        self.reset()
        lean = 7 - 8 * p
        self.trunk((0, 0, .50), lean)
        self.turn('head', X, -.6 * lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * .13, self.soles.y, self.soles.z)), Vector((sx * .10, -.25, 1)), self.SOLE)
        self.shrug(back=-11 + 27 * soft(p), up=2 - 5 * p, lean=lean)

    SOLE = -68

    def build_seatedrow(self):
        self.soles = Vector((0, -.80, .33))
        self._cable_row_body(0)
        co = self.torso()
        butt = (abs(co[:, 0]) < .2) & (abs(co[:, 1]) < .12)
        self.seat_top = top = float(co[butt, 2].min()) + .014
        self.box('Seat pad', (.32, .46, .075), (0, .03, top - .0375), 'pad', bevel=.026)
        self.box('Seat post', (.07, .07, top - .10), (0, .06, (top - .10) / 2 + .02), 'frame', bevel=.008)
        self.box('Floor rail', (.08, 1.62, .055), (0, -.62, .0275), 'frame', bevel=.01)
        self.box('Floor cross', (.46, .08, .05), (0, .16, .025), 'frame', bevel=.01)
        r = Matrix.Rotation(rad(self.SOLE), 3, 'X')
        for sx in (-1, 1):
            c = self.soles + r @ Vector((0, -.055, -self.rig.data.bones['foot_l'].head_local.z - .014))
            self.box(f'Plate {sx}', (.15, .33, .026), (sx * .13, c.y, c.z), 'frame', self.SOLE, bevel=.008)
        self.box('Plate arm', (.30, .05, .05), (0, self.soles.y - .13, .27), 'frame', bevel=.008)
        self.box('Plate post', (.05, .05, .26), (0, self.soles.y - .13, .15), 'frame', bevel=.008)
        self.column('m', 0, -1.52, 0, .86, 1.30)
        self._row_handle(self.empty('pull'))
        sh, reach = self.head('upperarm_l'), self.reach('l', .985)
        self.row_z = (.86, top + .330)
        self.row_y = [sh.y - math.sqrt(reach ** 2 - (sh.z - self.row_z[0]) ** 2 - (sh.x - .062) ** 2)]
        self._cable_row_body(1)
        co = self.torso()
        belly = (abs(co[:, 0]) < .08) & (abs(co[:, 2] - self.row_z[1]) < .05) & (co[:, 1] > -.28)
        self.row_y.append(float(co[belly, 1].min()) - .046)
        self.pose_seatedrow(0)

    def _row_handle(self, bar):
        for sx in (-1, 1):
            self.rod(f'Row grip {sx}', (sx * .062, 0, -.066), (sx * .062, 0, .066), .0165, 'rubber', bar, bevel=.002)
            for sz in (-1, 1):
                self.rod(f'Row arm {sx}{sz}', (sx * .062, 0, sz * .070), (0, -.13, sz * .012), .0075, 'steel', bar, seg=12)
                self.rod(f'Row end {sx}{sz}', (sx * .062, 0, sz * .062), (sx * .062, 0, sz * .078), .019, 'steel', bar, bevel=.003)
        self.rod('Row eye', (0, -.115, 0), (0, -.165, 0), .014, 'steel', bar, bevel=.003)

    def pose_seatedrow(self, p):
        self._cable_row_body(p)
        at = Vector((0, self.row_y[0] + (self.row_y[1] - self.row_y[0]) * p, self.row_z[0] + (self.row_z[1] - self.row_z[0]) * p))
        pulley = self.columns['m'][0]
        tilt = (at - pulley).normalized()
        m = Matrix((X, tilt, X.cross(tilt))).transposed().to_4x4()
        m.translation = at
        self.moving['pull'].matrix_world = m
        self.tow('m', at - tilt * .16)
        for s, sx in (('l', 1), ('r', -1)):
            pole = Vector((sx * (.45 + .65 * p), .25 + .55 * p, -1 + .55 * p))
            self.hold(s, at + X * sx * .062, m.to_3x3() @ Z, -Y, pole, .85)

    # --- used by several of the following --------------------------------------------------------------

    def _curl_bar(self):
        bar = self.empty('pull')
        self.rod('Curl bar', (-.33, 0, 0), (.33, 0, 0), .0140, 'steel', bar)
        for sx in (-1, 1):
            self.rod(f'Curl grip {sx}', (sx * .13, 0, 0), (sx * .31, 0, 0), .0160, 'rubber', bar, bevel=.002)
            self.rod(f'Curl tip {sx}', (sx * .325, 0, 0), (sx * .340, 0, 0), .0180, 'accent', bar, bevel=.003)
        self.rod('Curl eye', (0, 0, 0), (0, 0, .060), .013, 'steel', bar, bevel=.003)

    def _pull_bar_to(self, at):
        """Put the straight bar at `at` and run the cable to it."""
        m = across(X, self.columns['m'][0] - at).to_4x4()
        m.translation = at
        self.moving['pull'].matrix_world = m
        self.tow('m', at + m.to_3x3() @ Z * .055)

    # --- lateral raise ---------------------------------------------------------------------------------

    def build_cablelateral(self):
        for k, x in (('l', 1.12), ('r', -1.12)):
            self.column(k, x, -.06, 90 if x > 0 else -90, .16)
        for s in 'lr':
            self.handle(s)
        self.pose_cablelateral(0)

    def pose_cablelateral(self, p):
        self._stand(5)
        self.turn('head', X, -4)
        self.shrug(up=17 * soft(p * 1.1 - .1))
        for s, sx, other in (('l', 1, 'r'), ('r', -1, 'l')):        # each hand holds the cable from the far side
            d = swing((sx * .02, -.24, -1), (sx * .92, -.40, -.06), p)
            low = Vector((-sx * .26, -.46, -1)).normalized()
            fwd = (-Y + d * d.y).normalized()
            e = low.lerp(d * math.cos(rad(14)) + fwd * math.sin(rad(14)), soft(p * 1.7)).normalized()
            axis = Vector((-sx * .55 * (1 - p) ** 2, -1, 0))
            at = self.arm(s, d, e, axis, False)
            self.pull_handle(other, s, at + Y * (.016 * sx), (axis - e * axis.dot(e)).normalized())

    # --- straight-arm pulldown -------------------------------------------------------------------------

    def build_straightarm(self):
        self.column('m', 0, -1.06, 0, 2.02, 2.12)
        self._curl_bar()
        self.pose_straightarm(0)

    def pose_straightarm(self, p):
        self.reset()
        lean = 24 - 6 * p                                           # the trunk stays almost still
        self.trunk(self.legs(5, 15 - 4 * p, .150, 10), lean)
        self.turn('neck_01', X, -.16 * lean)
        self.turn('head', X, -.24 * lean)
        self.feet((.150, 0), 10)
        self.shrug(up=12 * (1 - p), back=6 * p, lean=lean)
        a, bend = rad(122 - 117 * p), rad(12)                       # only the shoulders move
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((0, -math.sin(a), -math.cos(a)))
            fwd = Vector((0, -math.cos(a), math.sin(a)))
            at = self.arm_to(s, .215, d, d * math.cos(bend) + fwd * math.sin(bend), X * -sx)
        self._pull_bar_to(Vector((0, at.y, at.z)))

    # --- biceps curl -----------------------------------------------------------------------------------

    def build_cablecurl(self):
        self.column('m', 0, -.74, 0, .16)
        self._curl_bar()
        self.pose_cablecurl(0)

    def pose_cablecurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        flex = rad(25 + 113 * p)
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm(s, Vector((sx * .10, -.13, -1)), Vector((0, -math.sin(flex), -math.cos(flex))), X * sx, False)
        at.x = 0
        self._pull_bar_to(at)

    # --- overhead triceps extension --------------------------------------------------------------------

    def build_overheadtri(self):
        self.column('m', 0, 1.06, 180, 1.05)
        self.rope()
        self.pose_overheadtri(0)

    def pose_overheadtri(self, p):
        lean = 17
        self.split_stance(-.30, .24, lean, .895)
        self.turn('neck_01', X, -4)
        self.turn('head', X, -4)
        self.shrug(up=16, lean=lean)
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((-sx * .02, -.56, .83)).normalized()         # the upper arms stay beside the head
            e = Matrix.Rotation(rad(-(122 - 114 * p)), 3, 'X') @ Vector((0, d.y, d.z)).normalized()
            thumb = self._index_side(e)
            e = Vector((-sx * (.26 - .22 * p), e.y, e.z))
            hands[s] = (self.arm(s, d, e, thumb, False), thumb)
        self.pull_rope('m', hands)

    # --- crunch ----------------------------------------------------------------------------------------

    def build_cablecrunch(self):
        self.box('Knee pad', (.56, .34, .045), (0, .02, .0225), 'pad', bevel=.018)
        self.column('m', 0, -.80, 0, 2.00, 2.10)
        self.rope()
        self.pose_cablecrunch(0)

    def pose_cablecrunch(self, p):
        self.reset()
        b = self.rig.data.bones
        knee = Vector((.13, -.02, .045 + .056))
        back = rad(7)                                               # the hips stay where they are
        hip = Vector((0, knee.y + b['thigh_l'].length * math.sin(back), knee.z + b['thigh_l'].length * math.cos(back) - .004))
        self.trunk(hip, 10 + 5 * p)
        for n, a in (('spine_01', 22), ('spine_02', 25), ('spine_03', 24)):
            self.turn(n, X, -1 + a * p)
        self.turn('neck_01', X, 4 + 10 * p)
        self.turn('head', X, 4 + 8 * p)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * knee.x, knee.y + b['calf_l'].length * .994, .054)), Vector((0, -1, -.8)), 168)
        head = self.pb('head').matrix @ b['head'].matrix_local.inverted()
        r = head.to_3x3()
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            at = head @ Vector((sx * .150, -.080, 1.715))
            axis = r @ Vector((0, 1, -.25))
            self.hold(s, at, axis, r @ Vector((0, .1, 1)), r @ Vector((sx * .30, -1, -.55)), .55)
            hands[s] = (at, -axis)
        self.pull_rope('m', hands, .46)                              # long enough to pass the head on both sides

    # --- used by several of the following --------------------------------------------------------------

    def _both_hands(self, at, axis, way, poles):
        """The left hand holds the handle, the right hand lies around the left one. way: where the knuckles point."""
        way = Vector(way).normalized()
        axis = (Vector(axis) - way * way.dot(Vector(axis))).normalized()
        side = way.cross(axis)
        self.hold('l', at, axis, way, poles[0], .4)
        self.cup('r', at + side * .046 - way * .012, -side, way, poles[1], self.loose)
        return axis

    def _strap(self, k, at, axis, fore):
        """The handle hangs in its cable; its strap keeps clear of the wrist where the cable runs back along the arm."""
        to = (self.columns[k][0] - at).normalized()
        to = (to - axis * to.dot(axis)).normalized()
        back = (-fore - axis * -fore.dot(axis)).normalized()
        a = math.degrees(to.angle(back))
        if a < 62:
            to = Matrix.Rotation(rad(62 - a), 3, back.cross(to)) @ to
        m = Matrix((axis, to.cross(axis), to)).transposed().to_4x4()
        m.translation = at
        self.moving['grip_l'].matrix_world = m
        self.tow(k, at + to * .16)

    def _fly(self, p, low, high, first, last, bend=24):
        """Both arms swing from `low` to `high` with the elbows still. first, last: where the thumbs point."""
        for s, sx in (('l', 1), ('r', -1)):
            a, b = (Vector((sx * v[0], *v[1:])).normalized() for v in (low, high))
            q = a.rotation_difference(b)
            turn = lambda more: Matrix.Rotation(q.angle * p + rad(more), 3, q.axis) @ a
            e = turn(bend)
            axis = Vector(first).lerp(Vector(last), p)
            axis.x *= sx
            axis = (axis - e * axis.dot(e)).normalized()
            self.pull_handle(s, s, self.arm(s, turn(0), e, axis, False), axis, X * (sx * .040 * p))

    def _side_column(self, side):
        """The weight stack stands beside the body, with a bar to hold on to."""
        x = side * .92
        self.column('m', x, -.04, side * 90, .16, 1.62)
        self.side_hold = Vector((x - side * .27, -.10, 1.10))
        for y in (-.185, .185):
            self.rod(f'Hold arm {y}', (x - side * .03, y - .04, 1.10), (self.side_hold.x, y - .04, 1.10), .0120, 'steel', seg=14)
        self.rod('Hold', (self.side_hold.x, -.27, 1.10), (self.side_hold.x, .20, 1.10), .0165, 'rubber', bevel=.002)
        self.box('Platform', (.21, .40, .050), (-.095, -.050, .025), 'frame', bevel=.008)
        self._cuff((side, 0, 0))

    def _side_leg(self, out, ahead, side):
        """The right leg stands. The left one is straight, `out` degrees to the side and `ahead` degrees in front."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0 = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z + .050
        shin, thigh = rad(4), rad(6)
        self.trunk((-.010, -a * math.sin(shin) + c * math.sin(thigh), z0 + a * math.cos(shin) + c * math.cos(thigh) - .003), 2)
        self.leg('r', Vector((-.085, 0, z0)), Vector((-.03, -1, 0)), 0, 4)
        o, f = rad(out), rad(ahead)
        way = Vector((math.sin(o), -math.sin(f), -math.cos(o) * math.cos(f))).normalized()
        self.leg('l', self.head('thigh_l') + way * (a + c) * .992, Vector((.03, -1, -.1)), -ahead * .6, 3)
        self.turn('foot_l', Y, -out * .85)
        calf = self.on_chest('calf_l')
        self.moving['cuff'].matrix_world = calf
        self.tow('m', calf @ self.cuff_ring)
        s = 'l' if side > 0 else 'r'
        self.hold(s, self.side_hold, Y, X * side, Vector((side * .2, .7, -1)), .7)
        self._hands_on_hips('r' if side > 0 else 'l')

    def _cuff(self, way=(0, -1, 0)):
        """A strap around the left ankle, its ring on the side `way`."""
        self.reset()
        co = np.array([v.co for v in self.body.data.vertices])
        foot, knee = self.rig.data.bones['foot_l'].head_local, self.rig.data.bones['calf_l'].head_local
        z = foot.z + .058
        centre = foot.lerp(knee, .058 / (knee.z - foot.z))
        near = co[(abs(co[:, 2] - z) < .025) & (co[:, 0] > 0)]
        self.cuff_at, r = Vector((centre.x, float((near[:, 1].max() + near[:, 1].min()) / 2), z)), None
        r = float(np.hypot(near[:, 0] - (near[:, 0].max() + near[:, 0].min()) / 2, near[:, 1] - self.cuff_at.y).max()) + .004
        self.cuff_at.x = float((near[:, 0].max() + near[:, 0].min()) / 2)
        cuff = self.empty('cuff')
        self.rod('Cuff', self.cuff_at - Z * .024, self.cuff_at + Z * .024, r, 'rubber', cuff, bevel=.006)
        self.cuff_ring = self.cuff_at + Vector(way) * (r + .012)
        self.rod('Cuff ring', self.cuff_at + Vector(way) * (r - .004), self.cuff_ring, .010, 'steel', cuff, seg=14, bevel=.003)

    def _grip_parts(self, root):
        """A single handle: the hand's axis is X, the cable leaves along Z."""
        self.rod('Handle', (-.062, 0, 0), (.062, 0, 0), .0165, 'rubber', root, bevel=.002)
        for sx in (-1, 1):
            self.rod(f'Handle end {sx}', (sx * .060, 0, 0), (sx * .072, 0, 0), .021, 'steel', root, bevel=.003)
            self.rod(f'Strap {sx}', (sx * .066, 0, .010), (sx * .010, 0, .150), .0060, 'cable', root, seg=10)
        self.rod('Eye', (0, 0, .138), (0, 0, .165), .013, 'steel', root, seg=14, bevel=.004)

    # --- close-grip lat pulldown -----------------------------------------------------------------------

    def build_closepulldown(self):
        self.GRIP = .066
        self._pull_bar, self._pull_hand = self._narrow_handle, self._narrow_hand
        self.build_pulldown()
        self.y_low -= .078                                          # the handle ends in front of the chest

    def pose_closepulldown(self, p):
        self.pose_pulldown(p)
        at = self.moving['pull'].matrix_world.translation.copy()
        m = Matrix.Rotation(rad(self._handle_tilt(p)), 4, 'X')
        m.translation = at
        self.moving['pull'].matrix_world = m
        self.stretch(self.cables[0], at + m.to_3x3() @ Z * .145, Vector((0, self.bar_y, self.top - .03)))

    @staticmethod
    def _handle_tilt(p):
        return 7 + 9 * abs(1 - 2 * p)                               # it leans a little toward the line of the forearms

    def _narrow_handle(self, bar):
        for sx in (-1, 1):
            x = sx * self.GRIP
            self.rod(f'Pull grip {sx}', (x, -.066, 0), (x, .066, 0), .0165, 'rubber', bar, bevel=.002)
            for sy in (-1, 1):
                self.rod(f'Pull arm {sx}{sy}', (x, sy * .070, 0), (0, sy * .012, .125), .0075, 'steel', bar, seg=12)
                self.rod(f'Pull end {sx}{sy}', (x, sy * .062, 0), (x, sy * .078, 0), .019, 'steel', bar, bevel=.003)
        self.rod('Pull eye', (0, 0, .110), (0, 0, .150), .014, 'steel', bar, bevel=.003)

    def _narrow_hand(self, s, sx, at, p):
        # Palms face each other, the elbows travel down in front of the ribs.
        pole = Vector((sx * (.45 - .10 * p), -.55 + .60 * p, -.7 - .3 * p))
        t = Matrix.Rotation(rad(self._handle_tilt(p)), 3, 'X')
        self.hold(s, at + X * sx * self.GRIP, t @ Y, t @ Z, pole, .75)

    # --- reverse-grip lat pulldown ---------------------------------------------------------------------

    def build_underpulldown(self):
        self.GRIP = .190
        self._pull_bar, self._pull_hand = self._straight_bar, self._under_hand
        self.build_pulldown()

    def pose_underpulldown(self, p):
        self.pose_pulldown(p)

    def _straight_bar(self, bar):
        self.rod('Pull bar', (-.52, 0, 0), (.52, 0, 0), .0145, 'steel', bar)
        for sx in (-1, 1):
            self.rod(f'Bar grip {sx}', (sx * .10, 0, 0), (sx * .28, 0, 0), .0165, 'rubber', bar, bevel=.002)
            self.rod(f'Bar tip {sx}', (sx * .510, 0, 0), (sx * .535, 0, 0), .0175, 'accent', bar, bevel=.003)
        self.rod('Bar eye', (0, 0, 0), (0, 0, .055), .014, 'steel', bar, bevel=.003)

    def _under_hand(self, s, sx, at, p):
        # Palms face the lifter, the elbows travel down in front of the ribs.
        pole = Vector((sx * (.42 - .16 * p), -.75 + .75 * p, -.45 - .55 * p))
        self.hold(s, at + X * sx * self.GRIP, X * sx, Vector((0, -.08, 1)), pole, .8)

    # --- single-arm lat pulldown -----------------------------------------------------------------------

    ONE_PULL = (.105, .255)         # how far the hand is from the middle, at the top and beside the shoulder

    def build_onepulldown(self):
        self._pull_bar = self._grip_parts
        self._pulldown_body = self._one_pull_body
        self._pull_hand = self._one_pull_hand
        self.build_pulldown()
        pad = next(o for o, _ in self.gear if o.name.startswith('Pad axle'))
        co = np.array([pad.matrix_world @ v.co for v in pad.data.vertices])
        q = Vector((0, float(co[:, 1].mean()), float(co[:, 2].mean())))
        for sx in (-1, 1):                                          # the free hand holds on to the end of the thigh pad
            self.rod(f'Pad grip {sx}', q + X * sx * .285, q + X * sx * .405, .0165, 'rubber', bevel=.003)
        self.pad_grip = q + X * -.340
        self._pulldown_body(raise_=0)
        sh = self.head('upperarm_l')
        self.z_low, self.y_low = sh.z + .030, sh.y - .075

    def _one_pull_body(self, raise_=0.0):
        self.reset()
        self.trunk((0, 0, self.seat), -6)
        self.turn('spine_03', X, -4 * (1 - raise_))
        self.turn('neck_01', X, 5)
        self.turn('head', X, 2 - 3 * raise_)
        self.feet((.20, -.40), 10, .5)
        self._one_blade('l', -6 + 24 * raise_, 10 * (1 - raise_))

    def _one_pull_hand(self, s, sx, at, p):
        at = at + X * (self.ONE_PULL[0] + (self.ONE_PULL[1] - self.ONE_PULL[0]) * soft(p))
        pole = Vector((.55 - .10 * p, -.70 + .85 * p, -.55 - .45 * p))
        self.hold('l', at, self._one_pull_axis(p), Vector((0, -.05, 1)), pole, .8)
        return at

    def _one_pull_axis(self, p):
        """The handle gives a little toward the line of the long arm."""
        return Vector((0, 1, .20 * (1 - p)))

    def pose_onepulldown(self, p):
        self._pulldown_body(raise_=(1 - p) ** 1.3)
        at = Vector((0, self.bar_y + (self.y_low - self.bar_y) * p ** 1.5, self.z_top + (self.z_low - self.z_top) * p))
        at = self._one_pull_hand('l', 1, at, p)
        if hasattr(self, 'pad_grip'):
            self.hold('r', self.pad_grip, X, Vector((0, -1, -.5)), Vector((-.45, .55, -1)), .8)
        pulley = Vector((0, self.bar_y, self.top - .03))
        m = across(self._one_pull_axis(p), pulley - at).to_4x4()
        m.translation = at
        self.moving['pull'].matrix_world = m
        eye = at + m.to_3x3() @ Z * .16
        far = (pulley - eye).length
        if not hasattr(self, 'one_rest'):
            self.one_rest = far
        up = far - self.one_rest
        self.moving['stack'].matrix_world = Matrix.Translation((0, 0, up))
        self.stretch(self.cables[0], eye, pulley)
        self.stretch(self.cables[1], Vector((0, self.tower, .66 + up)), Vector((0, self.tower, self.top - .03)))

    # --- single-arm row --------------------------------------------------------------------------------

    ONE_ROW = (.120, .165)          # how far the hand is from the middle, in front and at the waist

    def _one_row_body(self, p):
        self.reset()
        lean = 12 - 15 * p                                          # a little forward for the stretch, then upright
        self.trunk((0, 0, .50), lean)
        self.turn('head', X, -.6 * lean)
        for s, sx in (('l', 1), ('r', -1)):
            self.leg(s, Vector((sx * .13, self.soles.y, self.soles.z)), Vector((sx * .10, -.25, 1)), self.SOLE)
        self._one_blade('l', 2 - 5 * p, -13 + 29 * soft(p), lean)

    def build_onecablerow(self):
        self._cable_row_body, self._row_handle = self._one_row_body, self._grip_parts
        self.build_seatedrow()
        self._one_row_body(0)
        sh, reach = self.head('upperarm_l'), self.reach('l', .985)
        z = (.84, self.seat_top + .325)
        self.one_row = [Vector((self.ONE_ROW[0], sh.y - math.sqrt(reach ** 2 - (sh.z - z[0]) ** 2 - (sh.x - self.ONE_ROW[0]) ** 2), z[0]))]
        self._one_row_body(1)
        co = self.torso()
        side = (abs(co[:, 0] - self.ONE_ROW[1]) < .05) & (abs(co[:, 2] - z[1]) < .05) & (co[:, 1] > -.28)
        self.one_row.append(Vector((self.ONE_ROW[1], float(co[side, 1].min()) - .050, z[1])))
        self.columns['m'][2] = None
        self.pose_onecablerow(0)

    def pose_onecablerow(self, p):
        self._one_row_body(p)
        a, b = self.one_row
        at = a.lerp(b, p)
        pulley = self.columns['m'][0]
        m = across(Z, pulley - at).to_4x4()
        m.translation = at
        self.moving['pull'].matrix_world = m
        self.tow('m', at + m.to_3x3() @ Z * .16)
        self.hold('l', at, Z, -Y, Vector((.45 - .20 * p, .25 + .55 * p, -1 + .55 * p)), .85)
        self._hand_on_thigh('r', .275)

    # --- single-arm lateral raise ----------------------------------------------------------------------

    def build_onecablelateral(self):
        x = -.86
        self.column('m', x, -.06, -90, .16)
        self.handle('l')
        self.stay = Vector((x + .175, -.215, 1.14))                 # a bar on the front post of the station
        for z in (-.13, .13):
            self.rod(f'Hold arm {z}', self.stay + Vector((-.160, 0, z)), self.stay + Vector((0, 0, z)), .0110, 'steel', seg=14)
        self.rod('Hold', self.stay - Z * .150, self.stay + Z * .150, .0165, 'rubber', bevel=.002)
        self.pose_onecablelateral(0)

    def pose_onecablelateral(self, p):
        self._raise_one(p)
        d = swing((.02, -.24, -1), (.92, -.40, -.06), p)
        low = Vector((-.26, -.46, -1)).normalized()                 # the cable passes in front of the body
        fwd = (-Y + d * d.y).normalized()
        e = low.lerp(d * math.cos(rad(14)) + fwd * math.sin(rad(14)), soft(p * 1.7)).normalized()
        axis = Vector((-.55 * (1 - p) ** 2, -1, 0))
        at = self.arm('l', d, e, axis, False)
        self.pull_handle('m', 'l', at, (axis - e * axis.dot(e)).normalized())

    # --- front raise -----------------------------------------------------------------------------------

    def build_cablefrontraise(self):
        self.column('m', 0, .62, 180, .16)
        self._curl_bar()
        self.pose_cablefrontraise(0)

    def pose_cablefrontraise(self, p):
        self.reset()
        self.trunk(self.legs(4, 0, .210, 12), 3)                    # the cable runs between the legs
        self.feet((.210, 0), 12)
        self.shrug(up=10 * soft(p * 1.1 - .1), back=3)
        a, bend = rad(22 + 66 * p), rad(12)
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * .02, -math.sin(a), -math.cos(a)))
            fwd = Vector((0, -math.cos(a), math.sin(a)))
            at = self.arm(s, d, d * math.cos(bend) + fwd * math.sin(bend), X * -sx, False)
        at.x = 0
        self._pull_bar_to(at)

    # --- upright row -----------------------------------------------------------------------------------

    def build_cableuprightrow(self):
        self.UPRIGHT_GRIP = .215
        self._upright_path()
        self.column('m', 0, -.60, 0, .16)
        self._curl_bar()
        self.pose_cableuprightrow(0)

    def pose_cableuprightrow(self, p):
        self._upright_body(p)
        z = self.upright_z[0] + (self.upright_z[1] - self.upright_z[0]) * p
        for s, sx in (('l', 1), ('r', -1)):
            self._upright_hand(s, sx, z, p)
        self._pull_bar_to(Vector((0, self.upright_y, z)))

    # --- reverse fly -----------------------------------------------------------------------------------

    def build_cablereversefly(self):
        for k, x, high in (('l', 1.18, 1.80), ('r', -1.18, 1.70)):
            self.column(k, x, -.78, 90 if x > 0 else -90, high, 2.00)
        for s in 'lr':
            self.handle(s)
        self.pose_cablereversefly(0)

    def pose_cablereversefly(self, p):
        """The cables cross: each hand holds the one from the other side."""
        self._stand(1)
        self.shrug(back=-9 + 21 * soft(p))
        for s, sx in (('l', 1), ('r', -1)):
            open_, bend = 2 + 84 * p, 17
            flat = lambda a, z: Vector((sx * math.sin(rad(a)), -math.cos(rad(a)), z)).normalized()
            over = -.04 * sx * (1 - p)                              # one hand starts above the other, so the clips pass
            at = self.arm(s, flat(open_, -.07 + over), flat(open_ - bend, .02 + over), Z, False)
            self.pull_handle('r' if s == 'l' else 'l', s, at, Z)

    # --- y raise ---------------------------------------------------------------------------------------

    def build_cableyraise(self):
        for k, x in (('l', .46), ('r', -.46)):
            self.column(k, x, -1.34, 0, .16)
        for s in 'lr':
            self.handle(s)
        self.pose_cableyraise(0)

    def pose_cableyraise(self, p):
        self._stand(5)
        self.turn('head', X, -4)
        self.shrug(up=22 * soft(p))
        for s, sx, other in (('l', 1, 'r'), ('r', -1, 'l')):        # each hand holds the cable from the far side
            d = swing((sx * .02, -.42 - .06 * (sx > 0), -1), (sx * .50, -.22, 1), p)
            e = swing((-sx * .04, -.60 - .10 * (sx > 0), -1), (sx * .42, -.26, 1), p)
            axis = e.cross(X)
            at = self.arm(s, d, e, axis, False)
            e.normalize()
            self.pull_handle(other, s, at, (axis - e * axis.dot(e)).normalized())

    # --- shrug -----------------------------------------------------------------------------------------

    def build_cableshrug(self):
        self.SHRUG_GRIP, self.shrug_y = .225, 0
        high = [self._shrug_body(p) for p in (0, 1)]
        co = self.torso()
        front = (abs(co[:, 0]) < .30) & (co[:, 2] > high[0] - .03) & (co[:, 2] < high[1] + .03)
        self.shrug_y = float(co[front, 1].min()) - .0160 - .008
        self.column('m', 0, -.62, 0, .16)
        self._curl_bar()
        self.pose_cableshrug(0)

    def pose_cableshrug(self, p):
        at = Vector((0, self.shrug_y, self._shrug_body(p)))
        for s, sx in (('l', 1), ('r', -1)):
            self._hang(s, sx, at, self.SHRUG_GRIP, Vector((sx * .5, 1, .1)))
        self._pull_bar_to(at)

    # --- chest press -----------------------------------------------------------------------------------

    def build_cablepress(self):
        for k, x in (('l', 1.12), ('r', -1.12)):                    # wide enough that the cables pass outside the arms
            self.column(k, x, .76, 180, 1.42)
        for s in 'lr':
            self.handle(s)
        self.pose_cablepress(0)

    def pose_cablepress(self, p):
        self.split_stance(-.28, .30, 7, .890)
        self.turn('head', X, -5)
        self.shrug(back=9 - 19 * soft(p), lean=7)
        for s, sx in (('l', 1), ('r', -1)):
            d = swing((sx * .74, .30, -.62), (sx * .06, -1, -.05), p)
            e = Vector((-sx * (.06 + .06 * p), -1, .10 - .06 * p))
            axis = Vector((-sx, 0, 0))
            at = self.arm(s, d, e, axis, False)
            e.normalize()
            self.pull_handle(s, s, at, (axis - e * axis.dot(e)).normalized(), Z * -.090)  # the clip hangs below the forearm

    # --- incline fly -----------------------------------------------------------------------------------

    def build_inclinecablefly(self):
        self.BENCH = 30
        self._incline_bench()
        self._incline_press_body()
        y = self.head('upperarm_l').y - .06
        for k, x in (('l', 1.26), ('r', -1.26)):
            self.column(k, x, y, 90 if x > 0 else -90, .16)
        for s in 'lr':
            self.handle(s)
        self.pose_inclinecablefly(1)

    def pose_inclinecablefly(self, p):
        self._incline_press_body()
        a, bend = rad(6 + 78 * p), rad(20)                          # the elbow keeps its slight bend all the way
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx * math.sin(a), -.08 - .08 * p, math.cos(a))).normalized()
            shut = Vector((-sx * math.cos(a), 0, math.sin(a)))
            e = (d * math.cos(bend) + shut * math.sin(bend)).normalized()
            axis = Vector((0, 1, .30))
            at = self.arm(s, d, e, axis, False)
            self.pull_handle(s, s, at, (axis - e * axis.dot(e)).normalized())

    # --- low-to-high fly -------------------------------------------------------------------------------

    def build_lowfly(self):
        for k, x in (('l', 1.12), ('r', -1.12)):
            self.column(k, x, .34, 90 if x > 0 else -90, .16)
        for s in 'lr':
            self.handle(s)
        self.pose_lowfly(0)

    def pose_lowfly(self, p):
        self.split_stance(-.24, .30, 5, .892)
        self.turn('head', X, -4)
        self.shrug(back=8 - 13 * p, up=6 * p, lean=5)
        self._fly(p, (.62, .10, -.78), (-.02, -1, -.20), (.30, -1, .25), (.25, -.10, 1))

    # --- high-to-low fly -------------------------------------------------------------------------------

    def build_highfly(self):
        for k, x in (('l', 1.22), ('r', -1.22)):
            self.column(k, x, .26, 90 if x > 0 else -90, 1.96, 2.10)
        for s in 'lr':
            self.handle(s)
        self.pose_highfly(0)

    def pose_highfly(self, p):
        self.split_stance(-.24, .30, 13, .888)
        self.turn('head', X, -8)
        self.shrug(back=8 - 13 * p, lean=13)
        self._fly(p, (.93, .10, .26), (.10, -.62, -.78), (0, -.75, .70), (.10, -1, -.10))

    # --- hammer curl -----------------------------------------------------------------------------------

    def build_cablehammer(self):
        self.column('m', 0, -.76, 0, .16)
        self.rope()
        self.pose_cablehammer(0)

    def pose_cablehammer(self, p):
        self._stand(-1)
        self.shrug(back=5)
        flex = rad(30 + 108 * p)
        thumb = Vector((0, -math.cos(flex), math.sin(flex)))
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm_to(s, .105, Vector((sx * .10, -.23, -1)), Vector((0, -math.sin(flex), -math.cos(flex))), thumb)
            hands[s] = (at, -thumb)
        self.pull_rope('m', hands)

    # --- bayesian curl ---------------------------------------------------------------------------------

    def build_bayesian(self):
        self.column('m', .27, 1.06, 180, .16)
        self.handle('l')
        self.pose_bayesian(0)

    def pose_bayesian(self, p):
        self.split_stance(-.26, .30, 7, .885)
        self.turn('head', X, -4)
        self.shrug(back=8, lean=7)
        flex = rad(-12 + 126 * p)                                   # the elbow stays behind the body
        at = self.arm('l', Vector((.16, .36, -1)), Vector((.10 - .06 * p, -math.sin(flex), -math.cos(flex))), X, False)
        self.pull_handle('m', 'l', at, X)
        self._hands_on_hips('r')

    # --- single-arm curl -------------------------------------------------------------------------------

    def build_onecablecurl(self):
        self.column('m', .19, -.78, 0, .16)
        self.handle('l')
        self.pose_onecablecurl(0)

    def pose_onecablecurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        flex = rad(20 + 116 * p)
        at = self.arm('l', Vector((.10, -.10, -1)), Vector((.06 - .06 * p, -math.sin(flex), -math.cos(flex))), X, False)
        self.pull_handle('m', 'l', at, X)
        self._hands_on_hips('r')

    # --- overhead curl ---------------------------------------------------------------------------------

    def build_overheadcurl(self):
        for k, x in (('l', 1.36), ('r', -1.36)):
            self.column(k, x, 0, 90 if x > 0 else -90, 1.60)
        for s in 'lr':
            self.handle(s)
        self.pose_overheadcurl(0)

    def pose_overheadcurl(self, p):
        self._stand(0)
        self.shrug(up=9)
        flex = rad(12 + 116 * p)                                    # palms up, only the forearms move
        for s, sx in (('l', 1), ('r', -1)):
            d = Vector((sx, -.10, .06)).normalized()
            e = Vector((sx * math.cos(flex), -.10 * math.cos(flex) - .16 * math.sin(flex), math.sin(flex) + .06))
            at = self.arm(s, d, e, Y, False)
            e.normalize()
            self.pull_handle(s, s, at, (Y - e * e.y).normalized())

    # --- reverse curl ----------------------------------------------------------------------------------

    def build_cablereversecurl(self):
        self.column('m', 0, -.80, 0, .16)
        self._curl_bar()
        self.pose_cablereversecurl(0)

    def pose_cablereversecurl(self, p):
        self._stand(-1)
        self.shrug(back=5)
        q = rad(28 + 90 * p)
        for s, sx in (('l', 1), ('r', -1)):
            at = self.arm_to(s, .220, Vector((sx * .13, -.15, -1)), Vector((0, -math.sin(q), -math.cos(q))), X * -sx)
        self._pull_bar_to(Vector((0, at.y, at.z)))

    # --- single-arm triceps pushdown -------------------------------------------------------------------

    def build_onepushdown(self):
        self.column('m', 0, -.86, 0, 2.00, 2.10)
        self.handle('l')
        self.pose_onepushdown(0)

    def pose_onepushdown(self, p):
        """Palm down, the elbow stays at the side."""
        self._stand(8)
        self.turn('neck_01', X, -3)
        self.shrug(back=5, lean=8)
        flex = rad(102 - 84 * p)
        at = self.arm_to('l', .195, Vector((.12, -.17, -1)), Vector((0, -math.sin(flex), -math.cos(flex))), -X)
        self.pull_handle('m', 'l', at, -X)
        self._hands_on_hips('r')

    # --- triceps kickback ------------------------------------------------------------------------------

    def build_cablekickback(self):
        self.column('m', .36, -1.12, 0, .52)
        self.handle('l')
        self.pose_cablekickback(0)

    def pose_cablekickback(self, p):
        lean = 52
        self.reset()
        self.trunk((0, .16, .850), lean)
        self.turn('neck_01', X, -9)
        self.turn('head', X, -11)
        self.shrug(back=6, lean=lean)
        z = self.rig.data.bones['foot_l'].head_local.z
        self.leg('l', Vector((.115, .20, z)), Vector((.02, -1, 0)), 0, 5)
        self.leg('r', Vector((-.115, -.18, z)), Vector((-.06, -1, 0)), 0, 5)
        self._hand_on_thigh('r', .330)
        g = rad(lean)
        d = Vector((.27, math.sin(g), -math.cos(g))).normalized()   # level with the trunk, all the way
        fold = rad(lean + 2 - (lean - 4) * p)                       # until the forearm hangs down
        e = Matrix.Rotation(-fold, 3, 'X') @ Vector((0, d.y, d.z)).normalized()
        side = self._index_side(e)
        at = self.arm('l', d, Vector((.14, e.y, e.z)), side, False)
        self.pull_handle('m', 'l', at, side, X * .050)

    # --- glute kickback --------------------------------------------------------------------------------

    GLUTE_KICK_LEAN = 22

    def build_cablekick(self):
        y = -.84
        self.column('m', 0, y, 0, .14, 1.62)
        self.kick_hold = Vector((.165, y + .250, 1.13))
        for sx in (-1, 1):                                          # a bar on the front posts to hold on to
            self.rod(f'Hold arm {sx}', (sx * .185, y + .03, 1.13), (sx * .185, y + .250, 1.13), .0120, 'steel', seg=14)
        self.rod('Hold', (-.270, y + .250, 1.13), (.270, y + .250, 1.13), .0165, 'rubber', bevel=.002)
        self._cuff()
        self.pose_cablekick(0)

    def pose_cablekick(self, p):
        """Only the hip joint of the near leg moves, the trunk stays where it is."""
        self.reset()
        b = self.rig.data.bones
        a, c, z0, lean = b['calf_l'].length, b['thigh_l'].length, b['foot_l'].head_local.z, self.GLUTE_KICK_LEAN
        shin, thigh = rad(4), rad(11)
        hip = Vector((0, -a * math.sin(shin) + c * math.sin(thigh), z0 + a * math.cos(shin) + c * math.cos(thigh) - .002))
        self.trunk(hip, lean)
        self.turn('neck_01', X, -.25 * lean)
        self.turn('head', X, -.30 * lean)
        self.leg('r', Vector((-.070, 0, z0)), Vector((-.03, -1, 0)), 0, 4)
        back, bend = -8 + 44 * p, 28 - 10 * p + 9 * math.sin(math.pi * p)     # of the thigh from vertical, and of the knee, so that the shoe clears the floor
        way = lambda q: Vector((0, math.sin(rad(q)), -math.cos(rad(q))))
        ankle = self.head('thigh_l') + way(back) * c + way(back + bend) * a + X * .012
        self.leg('l', ankle, Vector((.03, -math.cos(rad(back)), -math.sin(rad(back)))), back + bend - 20 + 10 * p, 3)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, Vector((sx * self.kick_hold.x, self.kick_hold.y, self.kick_hold.z)), X * -sx, Vector((0, -1, .1)), Vector((sx * .6, .25, -1)), .8)
        calf = self.on_chest('calf_l')
        self.moving['cuff'].matrix_world = calf
        self.tow('m', calf @ self.cuff_ring)

    # --- hip abduction ---------------------------------------------------------------------------------

    def build_cableabduct(self):
        self._side_column(-1)
        self.pose_cableabduct(0)

    def pose_cableabduct(self, p):
        self._side_leg(1 + 32 * p, 12 - 2 * p, -1)                   # far enough ahead that the cable passes the other shin

    # --- hip adduction ---------------------------------------------------------------------------------

    def build_cableadduct(self):
        self._side_column(1)
        self.pose_cableadduct(0)

    def pose_cableadduct(self, p):
        self._side_leg(25 - 40 * p, 4 + 15 * p, 1)

    # --- pull-through ----------------------------------------------------------------------------------

    THROUGH = [(5, 18, 3), (7, 28, 24), (8, 35, 46), (8, 40, 64)]      # shin, knee and lean on the way down

    def build_pullthrough(self):
        self.column('m', 0, .98, 180, .24)
        self.rope()
        self.pose_pullthrough(1)

    def pose_pullthrough(self, p):
        """The hands hang on long arms and pass between the thighs, the hips push back and come through again."""
        self.reset()
        k = np.linspace(0, 1, len(self.THROUGH))
        shin, knee, lean = (float(np.interp(soft(p) * .3 + p * .7, k, v)) for v in np.array(self.THROUGH, float).T)
        self.trunk(self.legs(shin, knee - shin, .315, 30), lean)
        self.turn('neck_01', X, -.14 * lean)
        self.turn('head', X, -.18 * lean)
        self.KNEES_OUT = 12                                         # room for the arms
        self.feet((.315, 0), 30)
        self.shrug(back=4, lean=lean)
        sh, r = self.head('upperarm_l'), self.reach('l', .985)
        a = rad(lean - float(np.interp(lean, (3, 24, 46, 64), (29, 30, 31, 33))))      # so far the arms stay away from the trunk
        at = Vector((0, sh.y, sh.z)) + Vector((0, math.sin(a), -math.cos(a))) * math.sqrt(r * r - (sh.x - .036) ** 2)
        way, fore = (self.columns['m'][0] - at).normalized(), (at - Vector((0, sh.y, sh.z))).normalized()
        way = (way - fore * way.dot(fore) * .75).normalized()       # the rope bends a little where it leaves the fists
        hands = {}
        for s, sx in (('l', 1), ('r', -1)):
            c = at + X * sx * .036
            self.hold(s, c, -way, -Z, Vector((sx * .8, .8, .1)), .8)
            hands[s] = (c, way)
        self.pull_rope('m', hands, .30)

    # --- pallof press ----------------------------------------------------------------------------------

    def build_pallof(self):
        self.column('m', 1.34, -.30, 90, 1.27)
        self.handle('l')
        self.pose_pallof(0)

    def pose_pallof(self, p):
        self.reset()
        self.trunk(self.legs(9, 9, .235, 12), 4)
        self.turn('head', X, -3)
        self.feet((.235, 0), 12)
        self.shrug(up=-2, back=6 - 16 * p, lean=4)
        sh = self.head('upperarm_l')
        near = Vector((0, self.chest_front - .115, 1.265))
        far = Vector((0, sh.y - math.sqrt(self.reach('l', .982) ** 2 - sh.x ** 2 - (sh.z - 1.30) ** 2), 1.30))
        at = near.lerp(far, p)
        way = Vector((0, -1, .45 * (1 - p)))
        axis = self._both_hands(at, Z, way, [Vector((sx * 1, .30, -.95 - .4 * p)) for sx in (1, -1)])
        self._strap('m', at, axis, way.normalized())

    # --- woodchopper -----------------------------------------------------------------------------------

    def build_woodchop(self):
        self.column('m', 1.46, -.50, 90, 2.02, 2.16)
        self.handle('l')
        self.pose_woodchop(0)

    def pose_woodchop(self, p):
        """Hips, chest and arms turn together from the pulley to the opposite hip; the arms stay long."""
        go = lambda a, b: a + (b - a) * p
        self.reset()
        hip = self.legs(go(13, 17), go(14, 22), .270, 16)
        lean = go(-1, 17)
        self.trunk(hip + X * go(.025, -.035), lean)
        self.turn('pelvis', Z, go(20, -22))
        up = (self.pb('spine_03').tail - self.pb('spine_01').head).normalized()
        for n, a in (('spine_01', .22), ('spine_02', .36), ('spine_03', .42)):
            self.turn(n, up, a * go(32, -31))
        self.turn('head', X, go(-10, 4))
        self.feet((.270, 0), 16)
        sh = [self.head(f'upperarm_{s}') for s in 'lr']
        mid = (sh[0] + sh[1]) / 2
        a, e = rad(go(50, -57)), rad(go(36, -44))                   # where the arms point: to the side, and up
        way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        r, far = self.reach('l', .975), 9.0
        for s in sh:                                                # as far out as the longer way allows
            c = mid - s
            b = c.dot(way)
            far = min(far, -b + math.sqrt(b * b - c.length_squared + r * r))
        at = mid + way * far
        flat = Vector((math.cos(a), math.sin(a), 0))                # to the left of the arms
        axis = self._both_hands(at, Z, way, [flat * sx + Vector((0, 0, -.8)) for sx in (1, -1)])
        self._strap('m', at, axis, way)
