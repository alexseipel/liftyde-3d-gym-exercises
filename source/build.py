# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds the files in data/ from the code in this folder.

    python source/build.py barbell-squat plank      these two exercises, and their entries in index.json
    python source/build.py --all                    the figure and all exercises
    python source/build.py --all --check            writes nothing, says whether data/ is what the code makes

Needs Python 3.13 and `pip install -r source/requirements.txt`. docs/BUILD.md explains every step.
"""
import argparse
import gzip
import json
import multiprocessing
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'data'
FIGURE = 'figure'


def pack(arrays):
    """Puts arrays one after the other, each at a multiple of four. Returns the bytes and {name: [start, count]}."""
    data, at = b'', {}
    for name, a in arrays.items():
        if a.size:
            data += b'\0' * (-len(data) % 4)
            at[name] = [len(data), int(a.size)]
            data += a.tobytes()
    return data, at


def build(key, manner='calm'):
    """One exercise, or the figure: (id, bytes of its file, its entry in index.json)."""
    import export
    import life
    from exercises import EXERCISES, Session
    if key == FIGURE:
        s = Session(next(iter(EXERCISES)))
        data, at = pack(export.figure(s))
        return FIGURE, data, dict(file='figure.bin.gz', joints=len(s.rig.data.bones), arrays=at)
    s = Session(key)
    e = s.spec
    poses = export.poses(s)                                                      # 1. the key poses
    parts, gear = export.equipment(s)                                            # 2. the equipment
    motion, tempo = life.repetition(key, poses, e['beats'], manner, len(s.passing_lines))   # 3. the whole repetition
    data, at = pack({**motion, **gear})                                          # 4. the file
    short = lambda v: [round(x, 4) for x in v]
    return e['id'], data, dict(
        name=e['name'], equipment=e['equipment'], working=e['working'], helping=e['helping'], seconds=tempo['seconds'], tempo=tempo['tempo'],
        file=f"{e['id']}.bin.gz", joints=poses['quat'].shape[1], cables=len(s.cables),
        camera=dict(azimuth=e['az'], elevation=e['el'], target=short(e['at']), distance=e['dist'], lens=e['lens']),
        feet=[short(s.pb(f'foot_{h}').head.xy) for h in 'lr'], arrays=at, parts=parts,
        progress=tempo['progress'], breath=tempo['breath'], effort=tempo['effort'], breathDepth=tempo['breathDepth'])


def write_index(path, index):
    """One line per exercise, so that a change shows as one line."""
    index = dict(index)
    rows = ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in index.pop('exercises').items())
    path.write_text(json.dumps(index, indent=1)[:-2] + ',\n "exercises": {\n' + rows + '\n }\n}\n')


def main():
    path = sys.path[:]
    from exercises import EXERCISES
    sys.path[:] = path                                                           # Blender adds folders in which the other processes would not find it
    from life import N
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*', help='ids as in data/index.json')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--out', type=Path, default=DATA, help='another folder that holds an index.json')
    ap.add_argument('--manner', default='calm', help='calm or loose, see manner.py')
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1), help='how many at the same time')
    a = ap.parse_args()
    keys = {e['id']: k for k, e in EXERCISES.items()}
    wrong = [i for i in a.ids if i not in keys]
    if wrong or not (a.ids or a.all):
        sys.exit(f"Not known: {', '.join(wrong)}\n" * bool(wrong) + 'Choose from:\n  ' + '\n  '.join(keys))
    todo = [FIGURE, *EXERCISES] if a.all else [keys[i] for i in a.ids]
    index = json.loads((a.out / 'index.json').read_text())
    differs = 0
    with ProcessPoolExecutor(min(a.jobs, len(todo)), multiprocessing.get_context('spawn')) as pool:
        for name, data, entry in pool.map(build, todo, [a.manner] * len(todo)):
            entry = json.loads(json.dumps(entry))
            if a.check:
                old = index['figure'] if name == FIGURE else index['exercises'].get(name)
                file = a.out / entry['file']
                same = file.exists() and gzip.decompress(file.read_bytes()) == data and old == entry
                differs += not same
                print(f'{name}: ' + ('identical' if same else 'DIFFERENT'), flush=True)
                continue
            (a.out / entry['file']).write_bytes(gzip.compress(data, 9, mtime=0))
            if name == FIGURE:
                index['figure'] = entry
            else:
                index['exercises'][name] = entry
            print(f'{name}: {len(data) // 1024} KB', flush=True)
    if a.check:
        sys.exit(f'{differs} of {len(todo)} are different' if differs else 0)
    index['moments'] = N
    write_index(a.out / 'index.json', index)


if __name__ == '__main__':
    main()
