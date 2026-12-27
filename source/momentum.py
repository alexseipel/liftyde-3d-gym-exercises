# SPDX-License-Identifier: GPL-3.0-or-later
"""Movements that live from momentum are worked out, not posed: what is thrown flies as gravity and the pull on it allow.

    python momentum.py [swing]        works the movement out again and writes it to momentum.json, which the poses read (needs scipy)

The body is a chain seen from the side: legs on a standing foot, trunk with head, arms, and a weight hanging from the hands. Every
part has the mass and the balance point it has in people (Winter, Biomechanics and Motor Control of Human Movement, table 4.1).
A movement is a handful of angles over time, each a short row of sine waves, so it is smooth and closes on itself. `solve` looks for
the waves which obey the rules of a movement best: what a joint may push, where the feet can carry the load, what must not meet.
Nothing here is a spring: a body that has come to rest stays there.

Lengths in metres, masses in kilograms, angles in radians from hanging down (arms, weight) or standing up (trunk), forward is plus.
"""
import json
import sys
from pathlib import Path

import numpy as np

G = 9.81
BODY = 80.0
SHIN, THIGH, ANKLE, HIP_HALF = .453, .4206, .075, .100          # the figure's bones
TRUNK, ARM = .507, .600                                         # hip to shoulder; shoulder to the middle of the grip, seen from the side
MASS = dict(feet=.029 * BODY, shins=.093 * BODY, thighs=.200 * BODY, trunk=.578 * BODY, arms=.100 * BODY)
FILE = Path(__file__).with_name('momentum.json')
down = lambda a: np.stack([np.sin(a), -np.cos(a)], -1)          # the way a hanging part points
deg = np.degrees


class Waves:
    """Curves over one round of `period` seconds, as sine waves up to `top` times the round, at `n` moments, with speed and acceleration."""

    def __init__(self, top, n, period):
        t = np.arange(n) / n * 2 * np.pi
        k, w = np.arange(1, top + 1), 2 * np.pi / period
        c, s = np.cos(np.outer(t, k)), np.sin(np.outer(t, k))
        o = np.zeros((n, 1))
        self.x = np.hstack([o + 1, c, s])
        self.v = np.hstack([o, -s * k * w, c * k * w])
        self.a = np.hstack([o, -c * (k * w) ** 2, -s * (k * w) ** 2])
        self.size = 2 * top + 1


def chain(hip, lean, arms, weight, reach, half):
    """Where the balance points are. hip: forward and up from the middle of the ankles, reach: from the grip to the middle of the weight."""
    side = half - HIP_HALF
    foot = np.array([0, ANKLE])
    line = foot - hip
    far = np.sqrt((line ** 2).sum(-1) + side * side)
    along = (THIGH ** 2 - SHIN ** 2 + far ** 2) / (2 * far)
    bend = np.sqrt(np.maximum(THIGH ** 2 - along ** 2, 1e-6))
    ahead = np.stack([-line[:, 1], line[:, 0]], -1) / np.linalg.norm(line, axis=-1, keepdims=True)
    knee = hip + line * (along / far)[:, None] + ahead * bend[:, None]
    shoulder = hip + TRUNK * np.stack([np.sin(lean), np.cos(lean)], -1)
    hand = shoulder + ARM * down(arms)
    return dict(hip=hip, knee=knee, shoulder=shoulder, hand=hand, far=far,
                feet=np.broadcast_to(np.array([.06, .03]), hip.shape), shins=knee + (foot - knee) * .433, thighs=hip + (knee - hip) * .433,
                trunk=hip + .66 * (shoulder - hip), arms=shoulder + .50 * ARM * down(arms), weight=hand + reach * down(weight))


def loads(places, acc, spin, m, spin_weight, inertia):
    """What the movement asks for: where under the feet the load stands (m in front of the ankles), what it weighs (in body weights),
    the turn at hip, shoulders and grip (Nm) and the pull on the arms (N)."""
    pull = {k: np.stack([m[k] * acc[k][:, 0], m[k] * (acc[k][:, 1] + G)], -1) for k in m}
    about = lambda k, at: (places[k] - at)[:, 0] * pull[k][:, 1] - (places[k] - at)[:, 1] * pull[k][:, 0]
    turn = {'trunk': -m['trunk'] * (.503 * TRUNK) ** 2 * spin[:, 0], 'arms': m['arms'] * (.30 * ARM) ** 2 * spin[:, 1], 'weight': inertia * spin_weight}
    total = sum(pull.values())
    ground = np.zeros(2)
    moment = sum(about(k, ground) for k in m) + sum(turn.values())
    grip = about('weight', places['hand']) + turn['weight']
    return dict(stand=moment / total[:, 1], ground=total[:, 1] / (BODY * G),
                hip=sum(about(k, places['hip']) + turn[k] for k in ('trunk', 'arms', 'weight')),
                shoulder=sum(about(k, places['shoulder']) + turn[k] for k in ('arms', 'weight')), grip=grip,
                pull=np.linalg.norm(pull['weight'], axis=-1))


over = lambda x, limit, soft: np.logaddexp(0, (x - limit) / soft) * soft        # nothing below the limit, then growing


class Swing:
    """The two-handed kettlebell swing. The arms are ropes: they never lift the bell. The hips throw it, gravity brings it back."""
    PERIOD, WEIGHT, REACH, HALF = 1.45, 16.0, .157, .285            # seconds (41 a minute), kg, grip to the middle of the ball, stance
    TOP, BACK, GAP = 80, 56, 25                                     # arms at the top, trunk at the back, arms from the trunk where they lie on it
    KNEES, TURN = 34, .525                                          # bend at the back; the way down takes a little longer than the way up

    def __init__(self, top=7, n=96):
        self.w, self.n = Waves(top, n, self.PERIOD), n
        self.m = dict(MASS, weight=self.WEIGHT)
        t = np.arange(n) / n * 2 * np.pi                            # it starts at the top
        up = (1 + np.cos(t)) / 2
        fit = np.linalg.pinv(self.w.x)
        first = [-.02 - .16 * (1 - up) ** 2, .92 - .10 * (1 - up) ** 2, np.radians(-2 + 54 * (1 - up) ** 2), np.radians(-32 + 112 * up), np.radians(-45 + 125 * up)]
        self.start = np.concatenate([fit @ f for f in first])

    def track(self, z):
        c = z.reshape(5, -1)
        return [[w @ c[i] for i in range(5)] for w in (self.w.x, self.w.v, self.w.a)]

    def look(self, z):
        x, v, a = self.track(z)
        p = chain(np.stack(x[:2], -1), *x[2:5], self.REACH, self.HALF)
        h = self.PERIOD / self.n
        acc = {k: (np.roll(p[k], 1, 0) - 2 * p[k] + np.roll(p[k], -1, 0)) / h ** 2 for k in self.m}
        q = loads(p, acc, np.stack([a[2], a[3]], -1), self.m, a[4], self.WEIGHT * .05 ** 2)
        k = np.clip((p['far'] ** 2 - THIGH ** 2 - SHIN ** 2) / (2 * THIGH * SHIN), -1, 1)
        return x, v, a, p, dict(q, knee=deg(np.arccos(k)), gap=deg(x[3] + x[2]), lean=deg(x[2]), arms=deg(x[3]), weight=deg(x[4]))

    def rules(self, z):
        x, v, a, p, q = self.look(z)
        mg = self.WEIGHT * G
        rate = lambda s: (np.roll(s, -1) - np.roll(s, 1)) / 2 * self.n / self.PERIOD
        lying = 1 / (1 + np.exp((q['gap'] - self.GAP - 3) / 1.2))    # 1 where the arms lie on the body and can be pushed by it
        push = q['shoulder'] / (mg * ARM)
        swung = 1 / (1 + np.exp(-(q['arms'] - 25) / 5))              # 1 where the bell is out in front
        deep = 1 / (1 + np.exp((q['arms'] + 18) / 3))                # 1 while the bell is behind the legs: no bobbing there
        far = (THIGH + SHIN) * .9965
        r = [6 * push * (1 - lying), 1.5 * np.minimum(push, 0), .15 * push * lying,
             5 * q['grip'] / (mg * self.REACH), 3 * over(q['weight'] - q['arms'], 8, 2) / 5, 3 * over(q['arms'] - q['weight'], 24 - 14 * swung, 2) / 5,
             2.5 * over(self.GAP - q['gap'], 0, .4), 60 * over(p['far'], far, .0006) / .01,
             30 * (over(q['stand'], .155, .01) + over(-q['stand'], .03, .01)),
             .5 * over(q['lean'], self.BACK - 4, 2), 1.2 * over(-q['lean'], .5, .5), .4 * over(q['knee'], self.KNEES, 1), .25 * deep * (q['knee'] - self.KNEES + 2),
             .35 * swung * over(q['lean'], 1, .6), .5 * swung * over(q['knee'], 10.5, .5),
             .010 * a[0], .010 * a[1], .006 * a[2], .0012 * rate(q['hip']) / 10, 2 * over(.35 - q['ground'], 0, .05)]
        s = np.sqrt(1 / self.n)
        top = np.array([(q['arms'][0] - self.TOP) * 2, v[3][0] * 5, v[3][round(self.TURN * self.n)] * 3, (q['arms'].max() - self.TOP) * 2, (q['lean'].max() - self.BACK) * .6, (q['knee'].max() - self.KNEES) * .15])
        k = np.tile(np.r_[0, np.arange(1, self.w.size // 2 + 1), np.arange(1, self.w.size // 2 + 1)], 5)
        return np.concatenate([np.concatenate(r) * s, top, .004 * k ** 2 * z * np.repeat([2, 2, 1, 1, 1], self.w.size)])


def solve(movement, rounds=3):
    from scipy.optimize import least_squares
    z = movement.start
    for _ in range(rounds):
        z = least_squares(movement.rules, z, method='trf', x_scale='jac', max_nfev=150).x
    return z


def at(name, u):
    """The part `u` of a round: hip forward and up from the ankles (m), trunk, arms and weight (degrees), pull on the arms (times the weight)."""
    global _tables
    _tables = _tables or json.loads(FILE.read_text())
    c = _tables[name]
    k = np.arange(1, len(c['hip_forward']) // 2 + 1) * 2 * np.pi * u
    return [float(np.r_[1, np.cos(k), np.sin(k)] @ c[row]) for row in ROWS]


_tables = None
ROWS = 'hip_forward', 'hip_up', 'trunk', 'arms', 'weight', 'pull'
MOVEMENTS = {'swing': Swing}

if __name__ == '__main__':
    done = json.loads(FILE.read_text()) if FILE.exists() else {}
    for name in sys.argv[1:] or MOVEMENTS:
        s = MOVEMENTS[name]()
        z = solve(s)
        x, v, a, p, q = s.look(z)
        curves = [x[0], x[1], q['lean'], q['arms'], q['weight'], q['pull'] / s.WEIGHT / G]
        done[name] = dict(period=s.PERIOD, half=s.HALF, **{row: [round(float(c), 5) for c in np.linalg.pinv(s.w.x) @ curve] for row, curve in zip(ROWS, curves)})
        speed = np.linalg.norm(np.roll(p['weight'], -1, 0) - np.roll(p['weight'], 1, 0), axis=-1) / 2 * s.n / s.PERIOD
        print(name, 'misses its rules by', round(float((s.rules(z) ** 2).sum()), 2))
        print('    s   arms weight trunk knee  | weight at m, m/s | turn at shoulder, grip Nm | body weights on the floor, cm before the ankles | pull')
        for i in range(0, s.n, 4):
            print(f"{i / s.n * s.PERIOD:5.2f}  {q['arms'][i]:5.0f} {q['weight'][i]:5.0f} {q['lean'][i]:5.0f} {q['knee'][i]:5.0f}  | {p['weight'][i, 1]:5.2f} {speed[i]:5.1f} | {q['shoulder'][i]:5.0f} {q['grip'][i]:5.0f} | {q['ground'][i]:5.2f} {q['stand'][i] * 100:5.0f} | {q['pull'][i] / s.WEIGHT / G:4.1f}")
    FILE.write_text(json.dumps(done, indent=1).replace(',\n   ', ',').replace('[\n   ', '[').replace('\n  ]', ']') + '\n')
