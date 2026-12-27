# SPDX-License-Identifier: GPL-3.0-or-later
"""Who steps or jumps is carried by the ground alone: over a standing foot nobody can move faster or slower than gravity lets them,
and in the air nobody changes course. The poses do not know that. This finds the smallest shift of the hips, forward and to the
side, which makes a movement true: at every moment the push of the ground comes from under the soles (or hands) that stand there.

    shift, air = steadied(rotate, q, x, pivot, load, kg, rep)        for one whole round in even steps

What it solves is the balance of turning for body and load, as points with the masses people have: the ground pushes at
    sum m ((z'' + g) y - z y'') / sum m (z'' + g)
and that place must lie between the edges of what stands on the ground. Used by life.py for exercises with `carry` in manner.py.
Needs only numpy.
"""
import numpy as np

G, BODY = 9.81, 80.0
# Share of the body's weight, and between which joints it lies (None: hips to neck).
SEGMENT = [(.578, None), (.028, (8, 9)), (.022, (9, 10)), (.028, (27, 28)), (.022, (28, 29)), (.100, (45, 46)), (.0465, (46, 47)), (.0145, (47, 48)),
           (.100, (49, 50)), (.0465, (50, 51)), (.0145, (51, 52))]
# How much of a shift of the hips each part goes along with while the feet stand: thighs and shins hang between hip and foot.
ALONG = [1, 1, 1, 1, 1, .72, .22, 0, .72, .22, 0]
# Places on the soles of the standing figure: foot joints and toe joints with heel, balls and tips.
SOLES = {'l': (47, 48, [(.14, .075, 0), (.10, -.10, 0), (.18, -.10, 0)], [(.10, -.18, .002), (.17, -.17, .002)])}
SOLES['r'] = (51, 52, *[[(-x, y, z) for x, y, z in part] for part in SOLES['l'][2:]])
WAVES = 18                                                       # the shift is made of this many sine waves a round


def masses(x):
    """The body as points with a share of its weight, moments first: two for each part, as far apart as its weight is spread (Winter, table 4.1)."""
    hips, neck = (x[:, 45] + x[:, 49]) / 2, (x[:, 8] + x[:, 27]) / 2
    out = []
    for share, ends in SEGMENT:
        a, b = (hips, neck) if ends is None else (x[:, ends[0]], x[:, ends[1]])
        for side in (-1, 1):
            out.append((share / 2, a + ((.66 + side * .503) if ends is None else (.436 + side * .31)) * (b - a)))
    return out


def walked(n, stride):
    """Who walks in the picture stays in its middle, and the floor passes below. Two steps a round, each as in `pose_walkinglunge`: how far the
    picture is ahead of somebody who walks evenly (m, for every moment), and how far a whole round goes."""
    t = np.arange(n) / n
    w = t * 2 % 1
    return -stride * (np.floor(t * 2) + w * w * (3 - 2 * w) - t * 2), -2 * stride


def grounded(rotate, q, x, pivot, levels, dt, low=.020, slow=.35, drift=0.0):
    """Which places of the soles, and the hands, stand on the floor or on something `levels` high. Returns places (moments, n, 3) and whether each stands."""
    place = []
    for foot, toe, a, b in SOLES.values():
        for j, some in ((foot, a), (toe, b)):
            place += [x[:, j] + rotate(q[:, j], np.array(v) - pivot[j]) for v in some]
    wrists = len(place)
    for j in (10, 29):
        place.append(x[:, j] - [0, .03, .030])
    place = np.stack(place, 1)
    speed = np.linalg.norm((np.roll(place, -1, 0) - np.roll(place, 1, 0)) / (2 * dt) + [0, drift, 0], axis=-1)
    near = np.min([np.abs(place[..., 2] - h) for h in levels], 0) < low
    near[:, wrists:] = place[:, wrists:, 2] < .045
    return place, near & (speed < slow)


def steadied(rotate, q, x, pivot, load, kg, rep, hang=True, levels=(0,), edge=.012, central=1.2, stride=0.0, waves=WAVES):
    """How far the hips have to move aside and forward or back, moments first, and how much of each moment is spent in the air (0 to 1).
    central: how much the load is drawn to the middle of the feet, against leaving the poses as they are. stride: the step of somebody who walks."""
    n = len(x)
    dt = rep / n
    f = np.fft.rfftfreq(n, dt) * 2 * np.pi
    ahead, whole_way = walked(n, stride)
    x = x + np.outer(ahead, [0, 1, 0])[:, None]
    load = load if load is None else load + np.outer(ahead, [0, 1, 0])
    calm = lambda a, s=.035: np.fft.irfft(np.fft.rfft(a, axis=0) * np.exp(-(f * s) ** 2 / 2)[:, None], n, axis=0)
    second = lambda a: np.fft.irfft(np.fft.rfft(calm(a), axis=0) * -(f ** 2)[:, None], n, axis=0)
    parts = [(w * BODY, p, ALONG[i // 2]) for i, (w, p) in enumerate(masses(x))]
    if load is not None:
        parts.append((kg, load, 1.0 if hang else 0.0))
    push = sum(m * (second(p)[:, 2] + G) for m, p, _ in parts)
    place, stands = grounded(rotate, q, x, pivot, levels, dt, drift=whole_way / rep)
    on = stands.any(1)
    air = calm((~on).astype(float)[:, None], .03)[:, 0] if (~on).any() else np.zeros(n)
    t = np.arange(n) / n * 2 * np.pi
    k = np.arange(1, waves + 1)
    c, s = np.cos(np.outer(t, k)), np.sin(np.outer(t, k))
    w = 2 * np.pi / rep
    base = np.hstack([np.ones((n, 1)), c, s])
    bend = np.hstack([np.zeros((n, 1)), -c * (k * w) ** 2, -s * (k * w) ** 2])
    shift = np.zeros((n, 3))
    safe = np.maximum(push, .15 * BODY * G)
    whole = sum(m for m, *_ in parts)
    for axis in (0, 1):
        now = sum(m * ((second(p)[:, 2] + G) * p[:, axis] - p[:, 2] * second(p)[:, axis]) for m, p, _ in parts)
        gain = sum(m * a * ((second(p)[:, 2] + G)[:, None] * base - p[:, 2:] * bend) for m, p, a in parts)
        lo = np.where(stands, place[..., axis], np.inf).min(1) + edge
        hi = np.where(stands, place[..., axis], -np.inf).max(1) - edge
        lo, hi = np.where(on, lo, 0), np.where(on, hi, 0)
        middle = (lo + hi) / 2
        lo, hi = np.minimum(lo, middle), np.maximum(hi, middle)
        # in the air: the course of the balance point is straight
        course = sum(m * second(p)[:, axis] for m, p, _ in parts) / whole * .9 / G
        turn = bend * .9 / G
        z = np.zeros(base.shape[1])
        for _ in range(60):
            at = (now + gain @ z) / safe
            goal = np.clip(at, lo, hi)
            off = on & (np.abs(at - goal) > 1e-6)
            rows = [np.where(off, 30.0, 0)[:, None] * gain / safe[:, None], np.where(on, central, 0)[:, None] * gain / safe[:, None], np.where(on, 0, 30.0)[:, None] * turn, .5 * base, .05 * bend]
            want = [np.where(off, 30.0, 0) * (goal - now / safe), np.where(on, central, 0) * (np.where(axis, middle, now / safe) - now / safe), np.where(on, 0, -30.0) * course, np.zeros(n), np.zeros(n)]
            new = np.linalg.lstsq(np.vstack(rows), np.concatenate(want), rcond=None)[0]
            if np.abs(new - z).max() < 1e-5:
                break
            z = .5 * z + .5 * new
        shift[:, axis] = base @ z
    height = sum(m * calm(p, .02) for m, p, _ in parts)[:, 2] / whole
    fly = np.where(~on)[0]
    for one in np.split(fly, np.where(np.diff(fly) != 1)[0] + 1) if len(fly) else []:      # and up there it is a throw, from the first moment to the last
        if len(one) * dt > .12:
            s = (one - one[0]) * dt
            v = (height[one[-1]] - height[one[0]]) / s[-1] + G * s[-1] / 2
            shift[one, 2] = height[one[0]] + v * s - G * s * s / 2 - height[one]
    shift[:, 2] = calm(shift[:, 2:], .02)[:, 0]
    return shift, air
