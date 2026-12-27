# SPDX-License-Identifier: GPL-3.0-or-later
"""Reads what the exercises have built in Blender: the skinned body, the key poses, the equipment. All as whole numbers."""
import bpy
import numpy as np
from mathutils import Matrix

KEYS = 13                                                    # key poses from p = 0 to p = 1; an exercise may ask for more with keys=25


def i16(a, s):
    return np.clip(np.round(np.asarray(a) / s * 32767), -32767, 32767).astype('<i2')


def i8(a):
    return np.clip(np.round(np.asarray(a) * 127), -127, 127).astype('i1')


def four(n):
    """Normals take four bytes each, the last one is empty."""
    return np.c_[i8(n), np.zeros(len(n), 'i1')]


def triangles(o):
    """The finished surface of an object: one point and one normal per corner of every triangle."""
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', v)
    li = np.empty(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get('loops', li)
    lv = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get('vertex_index', lv)
    ln = np.empty(len(me.loops) * 3)
    me.corner_normals.foreach_get('vector', ln)
    ev.to_mesh_clear()
    return v.reshape(-1, 3)[lv[li]], ln.reshape(-1, 3)[li]


def weld(p, n):
    """Corners with the same place and normal become one vertex."""
    q = np.concatenate([np.round(p * 20000), np.round(n * 100)], 1).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    return p[first], n[first], inv.ravel()


def figure(s):
    """The body at rest with its four strongest bones per point, the shoes and the hair. Array names as in docs/FORMAT.md."""
    me = s.body.data
    n = len(me.vertices)

    def read(data, name, shape, kind=float):
        a = np.empty(int(np.prod(shape)), kind)
        data.foreach_get(name, a)
        return a.reshape(shape)
    me.calc_loop_triangles()
    bones = [b.name for b in s.rig.data.bones]
    slot = {g.index: bones.index(g.name) for g in s.body.vertex_groups if g.name in bones}
    joint, weight = np.zeros((n, 4), np.uint8), np.zeros((n, 4))
    for v in me.vertices:
        for k, (w, j) in enumerate(sorted(((g.weight, slot[g.group]) for g in v.groups), reverse=True)[:4]):
            joint[v.index, k], weight[v.index, k] = j, w
    weight = np.round(weight / weight.sum(1, keepdims=True) * 255).astype(int)
    weight[:, 0] += 255 - weight.sum(1)
    out = dict(position=i16(read(me.vertices, 'co', (n, 3)), 2.0), normal=four(read(me.attributes['fine_normal'].data, 'vector', (n, 3))),
               joint=joint, weight=weight.astype(np.uint8), muscle=read(me.attributes['muscle'].data, 'value', n, np.int32).astype(np.uint8),
               edge=i8(read(me.attributes['edge'].data, 'value', n) / .03), index=read(me.loop_triangles, 'vertices', len(me.loop_triangles) * 3, np.int64).astype('<u2'))
    # Shoes: one bone for each point, the foot or, in front of the ball, the toes. Soles are marked with 128.
    # Hair is stored with them, because it is drawn the same way: dark, and moved by one bone, the head.
    shoes, base = [], 0
    for o in s.shoes + [s.hair] * bool(s.hair):
        o.modifiers['Armature'].show_viewport = False
        for m in o.modifiers:
            if m.type == 'SUBSURF':
                m.levels = 1
        bpy.context.view_layer.update()
        p, q, idx = weld(*triangles(o))
        if o == s.hair:
            j = np.full(len(p), bones.index('head'))
        else:
            side = o.name[-1]
            front = p[:, 1] < s.rig.data.bones[f'ball_{side}'].head_local.y - .005
            j = np.where(front, bones.index(f'ball_{side}'), bones.index(f'foot_{side}')) + (128 if o.name.startswith('Sole') else 0)
        shoes.append((p, q, j.astype(np.uint8), idx + base))
        base += len(p)
    p, q, j, idx = (np.concatenate(a) for a in zip(*shoes))
    out.update(shoePosition=i16(p, 2.0), shoeNormal=four(q), shoeJoint=j, shoeIndex=idx.astype('<u2'))
    return out


def poses(s):
    """The key poses: turn and shift of every joint against its place at rest, and the length of the cables."""
    bones = [b.name for b in s.rig.data.bones]
    rest = [b.matrix_local.inverted() for b in s.rig.data.bones]
    quat, tran, stretch, last = [], [], [], None
    keys = s.spec.get('keys', KEYS)
    for i in range(keys):
        s.pose(i / (keys - 1))
        ms = [s.pb(b).matrix @ r for b, r in zip(bones, rest)] + [o.matrix_world for o in s.moving.values()] + [o.matrix_world for o in s.cables]
        q = [np.array(m.to_3x3().normalized().to_quaternion()) for m in ms]                 # w x y z
        if last is not None:
            q = [-a if np.dot(a, b) < 0 else a for a, b in zip(q, last)]
        last = q
        quat.append(q)
        tran.append([np.array(m.translation) for m in ms])
        stretch.append([o.matrix_world.to_scale().z for o in s.cables])
    return dict(quat=i16(quat, 1.0), tran=i16(tran, 3.0), stretch=i16(stretch, 3.0).reshape(keys, -1))


def equipment(s):
    """The equipment as triangles, sorted into parts: the same joint and the same material. Joint -1 stands still."""
    s.pose(0)
    bpy.context.view_layer.update()                          # matrix_local below needs parent and child from the same moment
    bones, roots, groups = len(s.rig.data.bones), list(s.moving), {}
    for o, mat in s.gear:
        if o in s.cables:
            key, m = (bones + len(roots) + s.cables.index(o), mat), Matrix.Identity(4)
        else:
            key, m = (bones + roots.index(o.parent.name) if o.parent else -1, mat), o.matrix_local.copy() if o.parent else o.matrix_world.copy()
        p, n = triangles(o)
        r = np.array(m)
        groups.setdefault(key, []).append((p @ r[:3, :3].T + r[:3, 3], n @ r[:3, :3].T))
    parts, gp, gn, gi, base = [], [], [], [], 0
    for (joint, mat), pieces in groups.items():
        p, n, idx = weld(*(np.concatenate(a) for a in zip(*pieces)))
        parts.append(dict(joint=joint, material=mat, first=sum(len(g) for g in gi), count=len(idx)))
        gp.append(p); gn.append(n); gi.append(idx + base)
        base += len(p)
    assert base <= 65536, f'{base} vertices: the equipment needs a simpler shape, an index has 16 bits'
    return parts, dict(gearPosition=i16(np.concatenate(gp), 3.0), gearNormal=four(np.concatenate(gn)), gearIndex=np.concatenate(gi).astype('<u2'))
