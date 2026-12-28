# SPDX-License-Identifier: GPL-3.0-or-later
"""Looks for equipment that passes through equipment, and for cables and bands that pass through equipment or the body.

    python source/collisions.py                        all exercises, about six minutes
    python source/collisions.py cable-fly hack-squat   only these
    python source/collisions.py --woman                the cables against her body instead of his
    python source/collisions.py --joints               also lists the parts that overlap because they belong together

It reads the finished files in data/, so it sees what the player draws, also between the stored moments. Two pieces that belong
together overlap for the whole repetition and stay in one place on at least one of them: a hub in its housing, a stack of weights on
its rods. Everything else that overlaps while one of the two moves is a fault, and the script ends with an error.

A line says: what in what with their sizes in cm, how deep in mm, when in the repetition from 0 to 1, for how much of it, and where
in metres (x to the figure's left, y to its back, z up). Hands on a bar and skin on a pad are not looked at.

Needs `pip install scipy numba` on top of requirements.txt, but not Blender.
"""
import argparse
import gzip
import json
import multiprocessing
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numba
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, QhullError, cKDTree

from life import inv, rotate, unit

DATA = Path(__file__).resolve().parent.parent / 'data'
STEPS = 192                                                  # four looks between two stored moments: the end of a lever goes 4 cm
DEEP = 3.0                                                   # mm that count: the files round to a tenth, edges are bevelled
PLACE = .035                                                 # m that the place of a joint may wander on the piece that carries it
HINGE = .075                                                 # m around a pivot that belong to it
MAT = .015                                                   # m: what lies this flat on the floor gives way
END = .06, .10                                               # m at both ends of a cable that count as clip or handle: for equipment, for the body
SKIN = 5.0, 8.0                                              # mm that a cable may press into the body: firm parts, soft ones
PARTS = {'head': [5, 6], 'trunk': [0, 1, 2, 3, 4, 7, 26], 'upper arm': [8, 27], 'forearm': [9, 28], 'hand': [*range(10, 26), *range(29, 45)],
         'thigh': [45, 49], 'shin': [46, 50], 'foot': [47, 48, 51, 52]}
SOFT = {'trunk', 'thigh', 'shin'}


@numba.njit(cache=True)
def depth(p, a, b, c):
    """How deep each point is inside the closed surface of the triangles a, b, c. 0 outside."""
    out = np.zeros(len(p))
    for i in range(len(p)):
        turns, near = 0.0, 1e9
        for k in range(len(a)):
            x, y, z = a[k] - p[i], b[k] - p[i], c[k] - p[i]
            lx, ly, lz = np.sqrt((x * x).sum()), np.sqrt((y * y).sum()), np.sqrt((z * z).sum())
            det = x[0] * (y[1] * z[2] - y[2] * z[1]) - x[1] * (y[0] * z[2] - y[2] * z[0]) + x[2] * (y[0] * z[1] - y[1] * z[0])
            turns += np.arctan2(det, lx * ly * lz + (x * y).sum() * lz + (x * z).sum() * ly + (y * z).sum() * lx)
            u, v, w = b[k] - a[k], c[k] - a[k], -x
            uu, uv, vv, wu, wv = (u * u).sum(), (u * v).sum(), (v * v).sum(), (w * u).sum(), (w * v).sum()
            det = uu * vv - uv * uv
            if det < 1e-18:
                continue
            s, r = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
            if s >= 0 and r >= 0 and s + r <= 1:             # the nearest point lies on the triangle
                d = ((w - s * u - r * v) ** 2).sum()
            else:                                            # or on one of its edges
                e, f, g = min(1.0, max(0.0, wu / uu)), min(1.0, max(0.0, wv / vv)), c[k] - b[k]
                h = min(1.0, max(0.0, -(y * g).sum() / (g * g).sum()))
                d = min(((w - e * u) ** 2).sum(), ((w - f * v) ** 2).sum(), ((y + h * g) ** 2).sum())
            near = min(near, d)
        if abs(turns) > np.pi:                               # half of 2 pi: the surface goes round the point
            out[i] = np.sqrt(near)
    return out


class Piece:
    """One closed piece of equipment, in the frame of the joint that moves it (-1: it stands still)."""

    def __init__(self, joint, material, triangles):
        self.joint, self.material = joint, material
        self.a, self.b, self.c = a, b, c = [np.ascontiguousarray(triangles[:, i]) for i in range(3)]
        corners = triangles.reshape(-1, 3)
        self.low, self.high = corners.min(0), corners.max(0)
        self.box = np.array(np.meshgrid(*zip(self.low, self.high))).reshape(3, -1).T
        # points on its surface, about 8 mm apart
        many = np.clip(np.ceil(np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2 / .64e-4), 1, 2500).astype(int)
        dice, k = np.random.default_rng(1), np.repeat(np.arange(len(a)), many)
        u, v = dice.random(len(k)), dice.random(len(k))
        u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
        self.surface = np.concatenate([a[k] + u[:, None] * (b - a)[k] + v[:, None] * (c - a)[k], corners])
        self.planes = None                                   # around a convex piece, which most are: much faster than its triangles
        try:
            hull = ConvexHull(corners)
            if abs((a * np.cross(b, c)).sum() / 6) > .97 * hull.volume:
                self.planes = np.unique(np.round(hull.equations, 5), axis=0)
        except QhullError:
            pass

    def inside(self, p):
        """How deep points are in this piece (m)."""
        out = np.zeros(len(p))
        near = np.where(((p > self.low) & (p < self.high)).all(1))[0]
        if len(near) and self.planes is not None:
            out[near] = np.maximum(0, -(p[near] @ self.planes[:, :3].T + self.planes[:, 3]).max(1))
        elif len(near):
            out[near] = depth(p[near], self.a, self.b, self.c)
        return out

    def __str__(self):
        size = 'x'.join(f'{v * 100:.0f}' for v in self.high - self.low)
        return f"{self.material} {size}{'' if self.joint < 0 else ' (moves)'}"


class Way:
    """Where a joint is at every step. Without turns and shifts it stands still."""

    def __init__(self, q=None, t=None):
        self.q, self.t = q, t

    def out(self, i, p):
        return p if self.q is None else rotate(self.q[i][None], p) + self.t[i]

    def into(self, i, p):
        return p if self.q is None else rotate(inv(self.q[i][None]), p - self.t[i])


def curve(a, u):
    """The smooth closed curve through the stored moments that the player draws, at the times u from 0 to 1."""
    x = u * len(a)
    i = np.floor(x).astype(int)
    t = (x - i).reshape(-1, *[1] * (a.ndim - 1))
    weights = -.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3
    return sum(w * a[(i + n - 1) % len(a)] for n, w in enumerate(weights))


def reader(entry):
    raw = gzip.decompress((DATA / entry['file']).read_bytes())
    return lambda name, kind='<i2': np.frombuffer(raw, kind, entry['arrays'][name][1], entry['arrays'][name][0])


def pieces(entry, read):
    if 'gearPosition' not in entry['arrays']:
        return []
    p, index = read('gearPosition').reshape(-1, 3) / 32767 * 3, read('gearIndex', '<u2').astype(int)
    _, same = np.unique(np.round(p * 5000), axis=0, return_inverse=True)
    out = []
    for part in entry['parts']:
        if part['joint'] >= entry['joints'] - entry['cables'] or part['material'] == 'cable':      # the cable above a stack ends inside it
            continue
        t = index[part['first']:part['first'] + part['count']].reshape(-1, 3)
        s = same.reshape(-1)[t]                              # corners in the same place join triangles to one piece
        links = coo_matrix((np.ones(2 * len(s)), (np.r_[s[:, 0], s[:, 1]], np.r_[s[:, 1], s[:, 2]])), shape=(same.max() + 1,) * 2)
        label = connected_components(links, directed=False)[1][s[:, 0]]
        out += [Piece(part['joint'], part['material'], p[t[label == n]]) for n in np.unique(label)]
    return out


def meet(a, b, way_a, way_b):
    """How deep (mm) two pieces are in each other at every step, and where: in the picture, on a and on b."""
    deep, where = np.zeros(STEPS), np.full((STEPS, 3, 3), np.nan)
    apart = lambda corners, piece: (corners.min(0) > piece.high).any() or (corners.max(0) < piece.low).any()
    for i in range(STEPS):
        if apart(way_b.into(i, way_a.out(i, a.box)), b) or apart(way_a.into(i, way_b.out(i, b.box)), a):
            continue
        in_b, in_a = b.inside(way_b.into(i, way_a.out(i, a.surface))), a.inside(way_a.into(i, way_b.out(i, b.surface)))
        d = max(in_b.max(), in_a.max())
        if d * 1000 < DEEP / 2:
            continue
        both = np.concatenate([way_a.out(i, a.surface[in_b > d / 3]), way_b.out(i, b.surface[in_a > d / 3])])
        middle = (both.min(0) + both.max(0)) / 2
        deep[i], where[i] = d * 1000, (middle, way_a.into(i, middle[None])[0], way_b.into(i, middle[None])[0])
    return deep, where


def wander(p):
    p = p[np.isfinite(p[:, 0])]
    return np.linalg.norm(p - np.median(p, 0), axis=1).max()


class Body:
    """The skin of a figure, to be placed at any moment."""

    def __init__(self, entry):
        read = reader(entry)
        self.p, self.n = read('position').reshape(-1, 3) / 32767 * 2, unit(read('normal', 'i1').reshape(-1, 4)[:, :3] / 127)
        self.j, self.w = read('joint', 'u1').reshape(-1, 4).astype(int), read('weight', 'u1').reshape(-1, 4) / 255
        names = np.empty(entry['joints'], object)
        for name, joints in PARTS.items():
            names[joints] = name
        self.part = names[self.j[np.arange(len(self.j)), self.w.argmax(1)]]

    def at(self, q, t):
        """Points and normals, blended with dual quaternions as in the player."""
        r = d = 0
        for i in range(4):
            a, b = q[self.j[:, i]], t[self.j[:, i]]
            w = np.where((a * q[self.j[:, 0]]).sum(-1) < 0, -self.w[:, i], self.w[:, i])[:, None]
            r = r + w * a
            d = d + w * .5 * np.concatenate([-(b * a[:, 1:]).sum(-1, keepdims=True), a[:, :1] * b + np.cross(b, a[:, 1:])], -1)
        size = np.linalg.norm(r, axis=-1, keepdims=True)
        r, d = r / size, d / size
        shift = 2 * (r[:, :1] * d[:, 1:] - d[:, :1] * r[:, 1:] + np.cross(r[:, 1:], d[:, 1:]))
        return rotate(r, self.p) + shift, rotate(r, self.n)


def look(entry, body):
    """(faults, joints) of one exercise, each as (how deep in mm, text)."""
    read, u = reader(entry), np.arange(STEPS) / STEPS
    q = unit(curve(read('rotation').reshape(-1, entry['joints'], 4) / 32767, u))
    t = curve(read('translation').reshape(-1, entry['joints'], 3) / 32767 * 3, u)
    gear = pieces(entry, read)
    rests = lambda j: j < 0 or np.ptp(t[:, j], 0).max() < .002 and np.abs((q[:, j] * q[:1, j]).sum(1)).min() > .99999
    still = {g.joint: rests(g.joint) for g in gear}
    way = {j: Way() if j < 0 else Way(q[:, j], t[:, j]) for j in still}

    def tell(what, thing, deep, place):
        i = int(deep.argmax())
        return deep.max(), f"{what} in {thing}: {deep.max():.0f} mm at {i / STEPS:.2f}, {(deep >= DEEP).mean() * 100:.0f} % of the time, at {' '.join(f'{v:.2f}' for v in place[i])}"

    faults, joints, hinges, rest = [], [], [], []
    for n, a in enumerate(gear):
        for b in gear[n + 1:]:
            if a.joint == b.joint or still[a.joint] and still[b.joint] or any(g.joint < 0 and g.high[2] < MAT for g in (a, b)):
                continue
            deep, where = meet(a, b, way[a.joint], way[b.joint])
            if deep.max() < DEEP:
                continue
            on = deep > 0
            loose = sorted((wander(where[on, 1]), wander(where[on, 2])))
            if on.mean() > .97 and loose[0] < PLACE:
                joints.append(tell(a, b, deep, where[:, 0]))
                if loose[1] < PLACE:                         # a pivot, not a slide
                    hinges.append(({a.joint, b.joint}, where[:, 0]))
            else:
                rest.append((a, b, deep, where[:, 0]))
    for a, b, deep, where in rest:
        for pair, at in hinges:                              # a lever may turn in its housing
            if pair == {a.joint, b.joint}:
                deep = np.where(np.linalg.norm(where - at, axis=1) < HINGE, 0, deep)
        if deep.max() >= DEEP:
            faults.append(tell(a, b, deep, where))

    if entry['cables']:
        long, first = curve(read('stretch').reshape(-1, entry['cables']) / 32767 * 3, u), entry['joints'] - entry['cables']
        line = lambda i, c, end: rotate(q[i, first + c][None], np.arange(end, long[i, c] - end, .008)[:, None] * np.array([[0, 0, 1.]])) + t[i, first + c]
        found = {}

        def note(c, thing, i, deep, points):
            d, at = found.setdefault((c, str(thing)), (np.zeros(STEPS), np.full((STEPS, 3), np.nan)))
            if deep.max() * 1000 > d[i]:
                d[i], at[i] = deep.max() * 1000, points[deep.argmax()]

        for i in range(STEPS):
            for c in range(entry['cables']):
                points = line(i, c, END[0])
                for g in gear if len(points) else ():
                    deep = g.inside(way[g.joint].into(i, points))
                    if deep.max() > 0:
                        note(c, g, i, deep, points)
            if i % 4 == 0:                                   # the body moves less between two looks
                skin, normal = body.at(q[i], t[i])
                near = cKDTree(skin)
                for c in range(entry['cables']):
                    points = line(i, c, END[1])
                    if not len(points):
                        continue
                    d, k = near.query(points, 6, distance_upper_bound=.12)
                    ok = np.isfinite(d).all(1)
                    d, k, points = d[ok], k[ok], points[ok]
                    sunk = (((points[:, None] - skin[k]) * normal[k]).sum(-1) < 0).all(1)
                    for part in np.unique(body.part[k[sunk, 0]]):
                        note(c, f'the {part}', i, np.where(sunk & (body.part[k[:, 0]] == part), d[:, 0], 0), points)
        for (c, thing), (deep, where) in found.items():
            if deep.max() >= (SKIN[thing[4:] in SOFT] if thing.startswith('the ') else DEEP):
                faults.append(tell(f'cable {c + 1}', thing, deep, where))
    return faults, joints


BODY = {}


def job(name, entry, figure):
    if not BODY:
        BODY['it'] = Body(figure)
    return name, *look(entry, BODY['it'])


def main():
    index = json.loads((DATA / 'index.json').read_text())
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*', help='ids as in data/index.json')
    ap.add_argument('--woman', action='store_true')
    ap.add_argument('--joints', action='store_true')
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1), help='how many at the same time')
    a = ap.parse_args()
    wrong = [i for i in a.ids if i not in index['exercises']]
    if wrong:
        sys.exit(f"Not known: {', '.join(wrong)}")
    ids, bad = a.ids or list(index['exercises']), 0
    with ProcessPoolExecutor(min(a.jobs, len(ids)), multiprocessing.get_context('spawn')) as pool:
        for name, faults, joints in pool.map(job, ids, [index['exercises'][i] for i in ids], [index['woman' if a.woman else 'figure']] * len(ids)):
            bad += bool(faults)
            for _, text in sorted(faults, reverse=True):
                print(f'{name}: {text}', flush=True)
            for _, text in joints if a.joints else ():
                print(f'  {name}, belongs together: {text}', flush=True)
    print(f'{len(ids) - bad} of {len(ids)} without a fault')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
