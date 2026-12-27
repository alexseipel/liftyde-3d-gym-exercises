# SPDX-License-Identifier: GPL-3.0-or-later
"""Life: turns the key poses of an exercise into one whole repetition over time, done by somebody who breathes.

The poses say how an exercise is done. What this adds is everything a body does around it:
- pace: somebody who has the weight under control, with a short rest where it turns
- breath: in while the weight goes down, held to brace, out during the lift
- company: hips, chest, shoulders and head go along with the weight, a moment later; nothing swings past its place
- small things: weight shifts between the feet, the bar is never quite level, two arms are never quite together

Feet stay on the floor and hands on the bar: arms and legs are solved again after the body has moved.
How much of all this an exercise gets is in manner.py. Needs only numpy: no Blender.
"""
import json
import math
import zlib
from pathlib import Path

import numpy as np

from carry import steadied
from manner import EXERCISES, MANNERS

N = 48                                                       # moments per rep, joined by the same curve as the poses
FINE = 720                                                   # steps per rep in which everything is worked out
BONES = 53
PELVIS, SPINE, NECK, HEAD = 1, (2, 3, 4), 5, 6
ARM = {'l': (7, 8, 9, 10), 'r': (26, 27, 28, 29)}            # collarbone, upper arm, forearm, hand
LEG = {'l': (45, 46, 47, 48), 'r': (49, 50, 51, 52)}         # thigh, shin, foot, toes
FINGERS = {'l': range(11, 26), 'r': range(30, 45)}
SIDE = {'l': 1, 'r': -1}
SKELETON = json.loads((Path(__file__).parent / 'skeleton.json').read_text())
PIVOT = np.zeros((BONES, 3))
PIVOT[SKELETON['root']] = SKELETON['pivot']
for j, _, *c in SKELETON['bones']:
    PIVOT[j] = c
rad = np.radians


# --- turns (quaternions w x y z) on arrays ---------------------------------------------------------------

def mul(a, b):
    w, x, y, z = np.moveaxis(a, -1, 0)
    s, t, u, v = np.moveaxis(b, -1, 0)
    return np.stack([w * s - x * t - y * u - z * v, w * t + x * s + y * v - z * u, w * u - x * v + y * s + z * t, w * v + x * u - y * t + z * s], -1)


def inv(q):
    return q * [1, -1, -1, -1]


def rotate(q, v):
    return v + 2 * np.cross(q[..., 1:], np.cross(q[..., 1:], v) + q[..., :1] * v)


def about(axis, degrees):
    a = rad(np.asarray(degrees, float))[..., None] / 2
    return np.concatenate([np.cos(a), np.sin(a) * np.asarray(axis, float)], -1)


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def between(a, b):
    """The shortest turn from direction a to direction b."""
    a, b = unit(a), unit(b)
    return unit(np.concatenate([1 + (a * b).sum(-1, keepdims=True), np.cross(a, b)], -1))


X, Y, Z = np.eye(3)


# --- signals over one rep --------------------------------------------------------------------------------

def calm(signal, seconds):
    f = np.fft.rfft(signal)
    w = 2 * math.pi * np.arange(len(f)) / REP
    return np.fft.irfft(f * np.exp(-(w * seconds) ** 2 / 2), len(signal))


def later(signal, seconds):
    f = np.fft.rfft(signal)
    return np.fft.irfft(f * np.exp(-2j * math.pi * np.arange(len(f)) / REP * seconds), len(signal))


def follow(signal, softly=.12, late=.06):
    """What a body does that goes along with `signal`: it comes a moment later and rounder, and never swings past."""
    return later(calm(signal, softly), late)


def drift(seed, waves=(1, .30)):
    """A slow wander that comes back to where it began."""
    r = np.random.default_rng(zlib.crc32(seed.encode()))
    t = np.arange(FINE) / FINE * 2 * math.pi
    s = sum(a * np.sin((i + 1) * t + r.uniform(0, 7)) for i, a in enumerate(waves))
    return s / np.abs(s).max()


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def breath(p):
    """How far a full breath moves points of the skin, at rest: the same sums as in src/shaders.js."""
    x, y, z = p.T
    s = lambda a, b, v: smooth((v - a) / (b - a))
    ribs, belly = s(1.02, 1.25, z) * (1 - s(1.33, 1.50, z)), s(.95, 1.04, z) * (1 - s(1.06, 1.19, z))
    front, back = s(.04, -.11, y), s(.02, .13, y)
    return np.stack([x * (.055 * ribs + .025 * belly), -front * (.021 * ribs + .013 * belly) + back * .004 * ribs, .006 * ribs], -1)


def travel(knots):
    """How far along a stretch is, from its speed at some moments: [(moment, speed), ...], both ends at rest."""
    x = np.linspace(0, 1, 2001)
    at, v = zip(*knots)
    at, v = np.array(at), np.array(v, float)
    i = np.clip(np.searchsorted(at, x, 'right') - 1, 0, len(at) - 2)
    k = (x - at[i]) / (at[i + 1] - at[i])
    speed = v[i] + (v[i + 1] - v[i]) * smooth(k)
    way = np.concatenate([[0], np.cumsum((speed[1:] + speed[:-1]) / 2)])
    return x, way / way[-1]


# Somebody who has the weight under control: it sets off and arrives softly and moves evenly between. In a maximal lift the
# bar's speed has two peaks (squat: PMC13507792; bench press: PMC6873133); shown as a loop that reads as a jerk.
LIFT = travel([(0, 0), (.40, 1.0), (.62, .95), (1, 0)])
LOWER = travel([(0, 0), (.32, 1.0), (.68, 1.0), (1, 0)])


class Rep:
    """When a rep moves, in FINE steps: p, and its two ways."""

    def __init__(self, beats):
        global REP
        REP = sum(b[0] for b in beats)
        self.t = np.arange(FINE) / FINE * REP
        ways, at, was = [], 0.0, 0.0
        for length, to in beats:
            if to != was:
                ways.append((at, at + length, was, to))
            at, was = at + length, to
        self.hold = len(ways) != 2 or abs((ways[0][1] - ways[0][0]) - (ways[1][1] - ways[1][0])) < .2
        p = np.zeros(FINE)
        at, was = 0.0, 0.0
        self.lift = min(ways, key=lambda w: w[1] - w[0])
        self.lower = max(ways, key=lambda w: w[1] - w[0])
        for length, to in beats:
            on = (self.t >= at - 1e-9) & (self.t < at + length)
            x = (self.t[on] - at) / length
            if self.hold or to == was:
                p[on] = was + (to - was) * x ** 3 * (10 - 15 * x + 6 * x * x)
            else:
                p[on] = was + (to - was) * np.interp(x, *(LIFT if at == self.lift[0] else LOWER))
            at, was = at + length, to
        p = calm(p, .045) if not self.hold else p
        self.p = np.clip((p - p.min()) / (p.max() - p.min()), 0, 1)

    def since(self, moment):
        """Seconds since a moment of the rep, going round."""
        return (self.t - moment) % REP

    def air(self):
        if self.hold:                                         # a hold: calm breaths
            s = self.since(0)
            return np.where(s < REP * .42, smooth(s / REP / .42), 1 - smooth((s / REP - .46) / .50))
        a, b = self.lower[:2]
        up, end = self.lift[:2]
        pause = (up - b) % REP
        out = up + .38 * (end - up)                           # held to brace until the hardest part is over
        s = self.since(out)
        after = lambda moment: (moment - out) % REP
        air = 1 - smooth(s / (.70 * (end - up) + .40))
        begin, full = after(a + .10 * (b - a)), after(b + .7 * pause)     # one long breath on the way down
        air = air + smooth((s - begin) / (full - begin))
        return calm(np.minimum(air, 1), .05)

    def effort(self):
        """Rises quickly as the lift begins, is highest where it is slowest, and never drops to nothing."""
        if self.hold:
            return np.full(FINE, .6)
        up, end = self.lift[:2]
        s = self.since(up)
        n = end - up
        e = np.where(s < n * .4, .45 + .55 * smooth(s / n / .4), np.where(s < n, 1 - .15 * smooth((s / n - .4) / .6), .45 + .40 * (1 - smooth((s - n) / .9))))
        return calm(e, .06)


    def brace(self):
        """The moment of getting set before a lift: chest up, shoulders down. It is let go once the weight has arrived."""
        if self.hold:
            return np.zeros(FINE)
        up, end = self.lift[:2]
        s = self.since(up - .42)
        n = end - up + .42
        return calm(smooth(s / .42) * (1 - smooth((s - n * .62) / (n * .38 + .35))), .12)


# --- one exercise ----------------------------------------------------------------------------------------

class Motion:
    """The key poses of an exercise as export.py measured them, at any p."""

    def __init__(self, poses, beats, how, lines=0):
        self.q = unit(poses['quat'] / 32767)                     # key poses, joints, w x y z
        self.t = poses['tran'] / 32767 * 3
        self.z = poses['stretch'] / 32767 * 3
        self.K, self.J = self.q.shape[:2]
        self.beats, self.cables = beats, self.z.shape[1]
        self.held = self.J - BONES - self.cables - lines         # gear that hands may carry, without cables and the lines of a passing floor
        self.corners, self.round = how.get('corners', .055), how.get('round')

    def at(self, p):
        """Turns, shifts and cable lengths at every p of an array. The corners that single poses put into a path are rounded off."""
        p = np.clip(p, 0, 1)
        if self.round:                                           # the way back is another one than the way there
            back = np.arange(len(p)) > p.argmax()
            p = np.arange(len(p)) / len(p) if self.round == 'even' else np.where(back, 1 - p / 2, p / 2)
            parts = [self.through((p + x) % 1) for x in (-self.corners / 2, 0, self.corners / 2)]
            parts = [(q * np.where((q * parts[1][0]).sum(-1, keepdims=True) < 0, -1, 1), t, z) for q, t, z in parts]
            return unit(.25 * parts[0][0] + .5 * parts[1][0] + .25 * parts[2][0]), *(.25 * parts[0][n] + .5 * parts[1][n] + .25 * parts[2][n] for n in (1, 2))
        aside = np.minimum(self.corners, np.minimum(p, 1 - p))   # both ends of the movement stay where they are
        parts = [self.through(x) for x in (p - aside, p, p + aside)]
        mix = lambda i: .25 * parts[0][i] + .5 * parts[1][i] + .25 * parts[2][i]
        return unit(mix(0)), mix(1), mix(2)

    def through(self, p):
        x = np.clip(p, 0, 1) * (self.K - 1)
        i = np.minimum(x.astype(int), self.K - 2)
        t = (x - i)[:, None]
        near = [np.maximum(i - 1, 0), i, i + 1, np.minimum(i + 2, self.K - 1)]
        if self.round:                                           # the last pose is the first one again
            near = [(i + n) % (self.K - 1) for n in (-1, 0, 1, 2)]
        w = [-.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3]
        same = lambda k: self.q[k] * np.where((self.q[k] * self.q[i]).sum(-1, keepdims=True) < 0, -1, 1)
        q = unit(sum(a[..., None] * same(k) for a, k in zip(w, near)))
        return q, sum(a[..., None] * self.t[k] for a, k in zip(w, near)), sum(a * self.z[k] for a, k in zip(w, near))


class Body:
    """Turns q and joint positions x of all bones over the rep; from both follow the shifts that are stored."""

    def __init__(self, q, t):
        self.q = q[:, :BONES].copy()
        self.x = rotate(self.q, np.broadcast_to(PIVOT, self.q.shape[:2] + (3,))) + t[:, :BONES]

    def carried(self, up, j):
        """Where bone `up` takes the joint of bone j."""
        return self.x[:, up] + rotate(self.q[:, up], PIVOT[j] - PIVOT[up])

    def shifts(self):
        return self.x - rotate(self.q, np.broadcast_to(PIVOT, self.x.shape))


def long(j, k):
    return float(np.linalg.norm(PIVOT[j] - PIVOT[k]))


def solve(s, was_s, was_e, was_w, w, q_up, q_low, a, b, out=0.0, sx=1):
    """A limb from s to w with the bend it had: new turns of its two bones and the place of the joint between them.
    out: degrees by which that joint swings away from the middle of the body, round the line from s to w."""
    v = w - s
    d = np.minimum(np.linalg.norm(v, axis=-1, keepdims=True), (a + b) * .99995)
    v = unit(v)
    bend = rotate(between(was_w - was_s, v), was_e - was_s)
    side = unit(bend - v * (bend * v).sum(-1, keepdims=True))
    across = np.cross(v, side)
    turn = rad(out * np.sign((across[:, 0] * sx).mean()) * np.ones(len(side)))[:, None]
    side = side * np.cos(turn) + across * np.sin(turn)
    x = (a * a - b * b + d * d) / (2 * d)
    e = s + v * x + side * np.sqrt(np.maximum(a * a - x * x, 0))
    return mul(between(was_e - was_s, e - s), q_up), mul(between(was_w - was_e, w - e), q_low), e


def tempo(motion, how):
    """The beats of the poses, a little slower where the weight goes up and where it turns."""
    if 'beats' in how:
        return how['beats']
    beats, was, out = motion.beats, 0.0, []
    quick = min(length for length, to in beats if length > .8)
    for length, to in beats:
        out.append([round(length * 1.15, 2) if to != was and length == quick < 2 else max(length, .22) if to == was else length, to])
        was = to
    return out


def live(motion, key, how, manner):
    """The whole rep. Returns turns, shifts, cable lengths of all joints in FINE steps, and the signals."""
    rep = Rep(tempo(motion, how))
    p, air, effort, brace = rep.p, rep.air(), rep.effort(), rep.brace()
    if 'work' in how:                                        # a movement that has its own rhythm says when its muscles pull
        effort = calm(np.interp(np.arange(FINE) / FINE * REP, *zip(*how['work'])), .05)
    get = lambda name, d=0.0: how.get(name, d)
    wander = lambda n: manner['drift'] * drift(f'{key} {n}')

    # Two dumbbells are never quite together.
    apart = get('apart') * manner['sides']
    hand_p = {'l': p, 'r': np.clip(later(p, .034 * apart) + .010 * apart * wander('apart') * np.sin(math.pi * p) ** 2, 0, 1)}
    q0, t0, z0 = motion.at(p)
    base = Body(q0, t0)
    side_q = {s: motion.at(hand_p[s]) for s in 'lr'}
    arms = {s: Body(*side_q[s][:2]) for s in 'lr'}

    # What pulls on the body: how far the hands reach out in front of the shoulders, and how the weight is thrown about.
    hands = (arms['l'].x[:, 10] + arms['r'].x[:, 29]) / 2
    reach = -(hands - (base.x[:, 8] + base.x[:, 27]) / 2)[:, 1]
    reach = (reach - reach.min()) / max(np.ptp(reach), .10)
    rise = np.fft.irfft(-(2 * math.pi * np.arange(FINE // 2 + 1) / REP) ** 2 * np.fft.rfft(calm(hands[:, 2], .05)), FINE) / 9.81
    jolt = rise / max(np.abs(rise).max(), .15)
    a, b_ = rep.lower[:2]
    caught = np.maximum(jolt, 0) * (rep.since(a + .5 * (b_ - a)) < .5 * (b_ - a) + .20) if not rep.hold else np.zeros(FINE)
    caught = calm(caught / max(caught.max(), .1), .04)
    drive = {'p': p, 'catch': caught, 'reach': reach, 'jolt': jolt, 'air': air, 'effort': effort, 'brace': brace, 'mid': np.sin(math.pi * p), 'late': smooth((p - .55) / .45), 'one': np.ones(FINE)}

    much = get('much', 1.7) * manner['size']

    def channel(name, *more):
        """A movement of the body: a sum of (what drives it, how much, how softly it follows)."""
        out = np.zeros(FINE)
        for scale, part in ((much, how.get(name, [])), (1, more)):
            for source, size, *soft in part:
                if source in ('jolt', 'catch'):
                    size *= manner['kick']
                out += scale * size * (follow(drive[source], *soft) if source not in ('air', 'one', 'brace') else drive[source])
        return out

    amount, stance = get('small', 1.0), get('stance', 1.0)
    upright = 0 if how.get('lying') else 1                    # who lies or leans on a pad breathes with the ribs only
    set_up, lungs = get('set', 1.0) * manner['set'], get('breath', 1.0) * manner['lungs']
    pitch = channel('pitch')
    hips = np.stack([amount * 7 * wander('side'), channel('back') + amount * 4 * wander('back'), channel('up')], -1) / 1000
    roll, yaw = amount * .7 * wander('roll') + .5 * stance * amount, amount * .9 * wander('yaw') + 1.2 * stance * amount
    spine = channel('spine', ('air', -2.6 * upright * lungs), ('brace', -2.4 * upright * set_up))
    neck, head = channel('neck', ('air', .8 * upright * lungs), ('brace', 1.2 * set_up)), channel('head', ('air', .6 * upright * lungs), ('brace', 1.4 * set_up))
    lift = {s: channel('shrug', ('air', 4.2 * lungs), ('brace', -2.6 * set_up)) + amount * 1.1 * wander('shoulder ' + s) for s in 'lr'}
    together = channel('blades', ('brace', 2.5 * set_up))
    swing, wrist = channel('swing'), channel('wrist')
    knees = {s: channel('knees') + amount * 1.5 * wander('knee ' + s) for s in 'lr'}
    elbows = {s: channel('elbows') + amount * 1.5 * wander('elbow ' + s) for s in 'lr'}

    # The trunk follows its own poses a moment later, from the bottom up.
    lag = get('lag', 1.0)
    trail = lambda seconds: np.clip(later(p, seconds * lag), 0, 1)
    b = Body(q0, t0)
    b.q[:, PELVIS] = mul(mul(mul(base.q[:, PELVIS], about(X, pitch)), about(Y, roll)), about(Z, yaw))
    b.x[:, PELVIS] = base.x[:, PELVIS] + hips
    aside, aloft = np.zeros((FINE, 3)), np.zeros(FINE)
    if 'carry' in how:                                       # steps and jumps: the ground has to be able to carry it
        carry = how['carry']
        load = t0[:, BONES:BONES + motion.held].mean(1) if carry.get('load') else None
        aside, aloft = steadied(rotate, base.q, base.x, PIVOT, load, carry.get('load', 0), REP, get('hands', 'path') != 'path', carry.get('levels', (0,)), stride=carry.get('stride', 0.0), waves=carry.get('waves', 18))
        b.x[:, PELVIS] += aside
    foot = {}
    for s, forward, turned in (('l', -13, 3.0), ('r', 8, -1.0)):    # nobody stands like a drawing: one foot a little ahead
        f = LEG[s][2]
        foot[s] = base.x[:, f] + Y * forward * stance / 1000 + aside * aloft[:, None], about(Z, turned * SIDE[s] * stance)
    if get('feet', 'floor') == 'floor':                       # hips never leave further than the legs reach
        for _ in range(4):
            for s in 'lr':
                t, k, f, _toe = LEG[s]
                v = b.carried(PELVIS, t) - foot[s][0]
                far = np.linalg.norm(v, axis=-1) - (long(t, k) + long(k, f)) * .9985
                b.x[:, PELVIS] -= unit(v) * np.maximum(far, 0)[:, None]
    up = PELVIS
    for j, seconds, extra in [(2, .010, spine / 3), (3, .022, spine / 3), (4, .034, spine / 3), (NECK, .055, neck), (HEAD, .080, head)]:
        own = Body(*motion.at(trail(seconds))[:2])
        b.q[:, j] = mul(mul(b.q[:, up], mul(inv(own.q[:, up]), own.q[:, j])), about(X, extra))
        b.x[:, j] = b.carried(up, j)
        up = j
    b.q[:, HEAD] = mul(b.q[:, HEAD], about(Z, amount * (1.8 * wander('head') - 1.5 * stance)))

    # A bar on the shoulders stays over the middle of the foot, however the trunk moves under it: the hips give way.
    if get('balance'):
        load = t0[:, BONES]
        away = b.x[:, 4] + rotate(mul(b.q[:, 4], inv(base.q[:, 4])), load - base.x[:, 4]) - load
        b.x[:, [PELVIS, 2, 3, 4, NECK, HEAD]] -= (away * Y)[:, None]

    # Where the hands go: along the path the exercise asks for, or with the body that carries them.
    mode = get('hands', 'path')
    gear_q, gear_x = q0[:, BONES:].copy(), t0[:, BONES:].copy()
    grip = {}
    shoulder = {}
    for s in 'lr':
        c, u, l, h = ARM[s]
        sx, a = SIDE[s], arms[s]
        turn = mul(about(Y, -sx * lift[s]), about(Z, sx * together))
        b.q[:, c] = mul(mul(b.q[:, 4], mul(inv(a.q[:, 4]), a.q[:, c])), turn)
        b.x[:, c] = b.carried(4, c)
        shoulder[s] = b.carried(c, u)
    # The bar tips a little, and both hands with it.
    tilt = mul(about(Y, get('tilt', 0) * .6 * wander('tilt')), about(Z, get('tilt', 0) * .5 * wander('twist')))
    centre = hands
    rest = np.zeros((FINE, 3))                                # a bar that touches the chest is lifted by the breath in it
    rest[:, 2] = get('touch') / 1000 * air * smooth((drive['p'] - .6) / .4)
    for s in 'lr':
        c, u, l, h = ARM[s]
        a = arms[s]
        if mode in ('chest', 'hips'):
            j = 4 if mode == 'chest' else PELVIS
            turn = mul(b.q[:, j], inv(a.q[:, j]))
            move = lambda v, turn=turn, j=j, a=a: b.x[:, j] + rotate(turn, v - a.x[:, j])
        elif mode == 'hang':
            own = shoulder[s] - a.x[:, u]
            if get('bar'):
                own = (shoulder['l'] - arms['l'].x[:, 8] + shoulder['r'] - arms['r'].x[:, 27]) / 2
            turn = about(X, swing)
            pivot = (arms['l'].x[:, 8] + arms['r'].x[:, 27]) / 2 if get('bar') else a.x[:, u]
            move = lambda v, own=own, pivot=pivot, turn=turn: pivot + own + rotate(turn, v - pivot)
        else:
            turn = tilt
            move = lambda v, turn=turn: centre + rest + rotate(turn, v - centre)
        grip[s] = (turn, move)

    for s in 'lr':
        c, u, l, h = ARM[s]
        a = arms[s]
        turn, move = grip[s]
        hand_x = move(a.x[:, h])
        if get('wrist'):                                      # the hand rolls round the bar it holds, or tips with the dumbbell
            roll_ = about(X, wrist)
            hold = hand_x if mode == 'hang' else move(t0[:, BONES]) + (hand_x - move(t0[:, BONES])) * X
            hand_x = hold + rotate(roll_, hand_x - hold)
            turn = mul(roll_, turn)
            if mode == 'hang':
                grip[s] = turn, (lambda v, w=a.x[:, h], x=hand_x, turn=turn: x + rotate(turn, v - w))
        hand_q = mul(turn, a.q[:, h])
        # A shoulder cannot go further from the hand than the arm is long: the shoulder blade gives way, softly from a little earlier.
        upper, lower = long(u, l), long(l, h)
        reach_ = np.linalg.norm(hand_x - b.carried(c, u), axis=-1)
        limit = reach_ - .005 * np.logaddexp(0, (reach_ - (upper + lower) * .9992) / .005)
        for _ in range(8):
            at = b.carried(c, u)
            v = hand_x - at
            far = np.linalg.norm(v, axis=-1) - limit
            goal = at + unit(v) * np.maximum(far, 0)[:, None] * 1.05
            b.q[:, c] = mul(between(at - b.x[:, c], goal - b.x[:, c]), b.q[:, c])
        at = b.carried(c, u)
        b.q[:, u], b.q[:, l], elbow = solve(at, a.x[:, u], a.x[:, l], a.x[:, h], hand_x, a.q[:, u], a.q[:, l], upper, lower, elbows[s], SIDE[s])
        b.x[:, u], b.x[:, l], b.q[:, h], b.x[:, h] = at, elbow, hand_q, hand_x
        for f in FINGERS[s]:
            b.q[:, f] = mul(turn, a.q[:, f])
            b.x[:, f] = hand_x + rotate(turn, a.x[:, f] - a.x[:, h])

    # Legs: the feet stay where they are, unless the exercise hangs.
    for s in 'lr':
        t, k, f, toe = LEG[s]
        at = b.carried(PELVIS, t)
        if get('feet', 'floor') == 'floor':
            place, turned = foot[s]
            b.q[:, t], b.q[:, k], knee = solve(at, base.x[:, t], base.x[:, k], base.x[:, f], place, base.q[:, t], base.q[:, k], long(t, k), long(k, f), knees[s], SIDE[s])
            b.x[:, t], b.x[:, k], b.x[:, f], b.q[:, f] = at, knee, place, mul(turned, base.q[:, f])
            b.q[:, toe], b.x[:, toe] = mul(turned, base.q[:, toe]), place + rotate(turned, base.x[:, toe] - base.x[:, f])
        else:
            loose = channel('legs')
            above = PELVIS
            for j, part in ((t, 1), (k, .8), (f, 0), (toe, 0)):
                b.q[:, j] = mul(mul(b.q[:, above], mul(inv(base.q[:, above]), base.q[:, j])), about(X, part * loose))
                b.x[:, j] = b.carried(above, j)
                above = j

    # Equipment that hands or body carry goes with them.
    gear = gear_q, gear_x
    carried = get('gear', 'hands' if mode != 'path' or get('tilt') or apart else None)
    if carried:
        for i in range(motion.held):
            left = np.linalg.norm(gear_x[0, i] - arms['l'].x[0, 10]) < np.linalg.norm(gear_x[0, i] - arms['r'].x[0, 29])
            s = 'l' if get('bar') or left else 'r'
            own_q, own_t, _ = side_q[s] if apart else (q0, t0, None)
            turn, move = grip[s]
            gear_q[:, i], gear_x[:, i] = mul(turn, own_q[:, BONES + i]), move(own_t[:, BONES + i])
    return np.concatenate([b.q, gear[0]], 1), np.concatenate([b.shifts(), gear[1]], 1), z0, dict(p=p, air=air, flex=effort, base=base, body=b, arms=arms, reach=reach, jolt=jolt)


def sampled(a):
    return a[:: FINE // N]


def repetition(key, poses, beats, manner='calm', lines=0):
    """The key poses of an exercise -> its whole repetition in N moments: whole numbers for the file, and what index.json says about it."""
    how = EXERCISES.get(key, {})
    motion = Motion(poses, beats, how, lines)
    q, t, z, info = live(motion, key, how, MANNERS[manner])
    q, t, z = sampled(q), sampled(t), sampled(z)
    for i in range(1, N):                                     # neighbours on the same side, so they can be mixed
        q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    whole = lambda a, s: np.clip(np.round(a / s * 32767), -32767, 32767).astype('<i2')
    signal = lambda name, digits: [round(float(v), digits) for v in sampled(info[name])]
    return dict(rotation=whole(q, 1), translation=whole(t, 3), stretch=whole(z, 3)), dict(
        seconds=round(REP, 3), tempo=tempo(motion, how), progress=signal('p', 4), breath=signal('air', 3), effort=signal('flex', 3), breathDepth=how.get('full', 1.0))
