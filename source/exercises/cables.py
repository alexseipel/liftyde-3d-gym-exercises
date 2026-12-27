# SPDX-License-Identifier: GPL-3.0-or-later
"""Cable stations. A column is a weight stack with a pulley at any height. The cable runs from there to a rope, a bar or a
handle, and the weights rise by half of what the hands pull out, as on most stations."""
import math

from mathutils import Matrix, Vector

from scene import UP_FIRST, X, Y, Z, positions, rad, soft, swing, update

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
}


def across(axis, toward):
    """A handle's own frame: X along the hand's axis, Z as far toward the pulley as that allows."""
    x = Vector(axis).normalized()
    z = Vector(toward)
    z = (z - x * z.dot(x)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()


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

    def pull_handle(self, k, s, at, axis):
        m = across(axis, self.columns[k][0] - at).to_4x4()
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
            open_, bend = rad(97 - 100 * p), rad(24)                # the elbow keeps its angle, only the shoulder moves
            flat = lambda a, z: Vector((sx * math.sin(a), -math.cos(a), z)).normalized()
            d, e = flat(open_, -.20 + .03 * p), flat(open_ - bend, -.10 + .06 * p)
            axis = Vector((0, -.25 * (1 - p), 1))
            at = self.arm(s, d, e, axis, False)
            self.pull_handle(s, s, at, (axis - e * axis.dot(e)).normalized())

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
            self.pull_handle(other, s, at + Y * (.012 * sx), (axis - e * axis.dot(e)).normalized())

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
            at = head @ Vector((sx * .140, -.080, 1.715))
            axis = r @ Vector((0, 1, -.25))
            self.hold(s, at, axis, r @ Vector((0, .1, 1)), r @ Vector((sx * .30, -1, -.55)), .55)
            hands[s] = (at, -axis)
        self.pull_rope('m', hands, .30)
