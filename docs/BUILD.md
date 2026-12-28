# From code to animation

No motion in this repository was recorded or animated by hand. Every exercise is a short Python program that says where the body is at each point of a repetition. `source/` holds these programs for all 292 exercises and the scripts that turn them into the files in `data/`.

## Build it

You need Python 3.13. Blender comes as a Python package, so you do not have to install the program. A graphics card is not needed.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r source/requirements.txt

.venv/bin/python source/build.py barbell-squat plank     # these two
.venv/bin/python source/build.py --all                   # both figures and all exercises, about six minutes on four cores
.venv/bin/python source/build.py --all --check           # writes nothing, compares with data/
```

With the versions in `requirements.txt` on Linux, the check says `identical` for every file: the code gives the same bytes that lie in `data/`. Another Blender version or processor may differ in the last digit.

## What happens on the way

```
source/exercises/*.py ─┐
source/figure.blend ───┴─ scene.py ── export.py ─── 13 key poses ── life.py ── 48 moments ─┐
                                          │                            │                   ├─ build.py ── data/<id>.bin.gz
                                          │                       manner.py                │              data/index.json
                                          └────────────── equipment as triangles ──────────┘
```

1. **Stage** (`scene.py`). Loads the figure: a body of 61,000 triangles on 53 joints, and its shoes. It offers the tools to place it, such as "put this hand on the bar" or "tip the trunk forward by 40 degrees".
2. **Exercise** (`exercises/`). `build_<key>` makes the equipment from bars, blocks and discs. `pose_<key>(p)` places body and equipment for one point of the movement; `p` is 0 at the start and 1 at the far end.
3. **Key poses** (`export.py`). Calls the pose at 13 points from 0 to 1 and writes down the turn and shift of every joint. The equipment becomes triangles, sorted by the joint it hangs on and its material.
4. **Life** (`life.py`, `manner.py`). The key poses know nothing about time. This step makes one whole repetition of 48 moments out of them: tempo, breathing, a trunk that follows a moment later, two arms that are never quite together. Afterwards arms and legs are solved again, so that hands stay on the bar and feet on the floor. For steps such as the lunge, `carry.py` also moves the hips until the feet on the ground could really carry the movement. This part uses only numpy.
5. **File** (`build.py`). Puts all numbers into one binary file per exercise and the description into `data/index.json`. [FORMAT.md](FORMAT.md) explains both.

`figure.blend` is the starting point and not made by code in this repository. You can open it in Blender. `build.py --all` also writes the body from it to `data/figure.bin.gz`.

`figure-woman.blend` is the second figure. Exercises are always built with the man. She has her joints in the same places, touches benches and floors with the same surfaces, and takes over his motions as they are, so an exercise is written only once. `build.py figure woman` writes both bodies and stops if one of her joints is not where his is.

## Make your own exercise

As an example, a warm-up: lift a stick from the thighs to over the head with straight arms.

**1. Describe it.** Add an entry to `EXERCISES` at the top of `source/exercises/bodyweight.py`:

```python
    'reach': dict(id='stick-overhead-reach', name='Overhead reach', equipment='Stick', working=['front delts'], helping=['traps'],
        beats=UP_FIRST, az=40, el=8, at=(0, -.05, 1.12), dist=10.0, lens=95),
```

`reach` is the key for the code, `id` the name of the file. `working` and `helping` are muscle names from the list `muscles` in `data/index.json`. `beats` is the tempo as `(seconds, p at the end)`; `UP_FIRST` starts with the effort, `DOWN_FIRST` with lowering the weight. The rest is the camera: `az` and `el` in degrees around the point `at`, `dist` in metres, `lens` in millimetres.

**2. Write the two functions** at the end of the class in the same file:

```python
    # --- overhead reach -----------------------------------------------------------------------------

    def build_reach(self):
        stick = self.empty('stick')
        self.rod('Stick', (-.60, 0, 0), (.60, 0, 0), .014, 'pad', stick)

    def pose_reach(self, p):
        self._stand(1)
        self.shrug(up=20 * soft(p))                                 # the shoulder blades rise with the arms
        turn = rad(12 + 160 * p)                                    # of the arms, from hanging straight down
        way = Vector((0, -math.sin(turn), -math.cos(turn)))
        shoulders = (self.head('upperarm_l') + self.head('upperarm_r')) / 2
        at = shoulders + way * self.reach('l', .97)
        self.moving['stick'].matrix_world = Matrix.Translation(at)
        for s, sx in (('l', 1), ('r', -1)):
            self.hold(s, at + X * sx * .24, X * -sx, way, Vector((sx, 0, -.3)), .5)
```

**3. Build it**, then look at it with the player:

```sh
.venv/bin/python source/build.py stick-overhead-reach
```

```js
await Player.create(canvas, { exercise: 'stick-overhead-reach' });
```

The demo page lists it as well: run `npm start` and open http://localhost:8080/#stick-overhead-reach. Its button needs a small picture of the man and one of the woman, which `node tools/thumbs.cjs stick-overhead-reach` makes (needs [Playwright](https://playwright.dev)).

**4. Give it some life.** Without an entry in `source/manner.py` the figure breathes and shifts its weight a little. An entry says more, for example that the head follows the bar. Most exercises take a family such as `CURL`, `PRESS` or `HINGE` and change one or two things. All words are explained at the top of that file.

### Tools for poses

The world is in metres, z points up, the figure looks towards negative y and its left side is at positive x. Sides are `'l'` and `'r'`. Start every pose with `reset()`, `_stand()` or one of the other bodies, then work from the hips outwards.

| Call | Does |
|---|---|
| `trunk(hip, lean)` | Puts the hips at a point and tips the trunk forward |
| `legs(shin, thigh, half, toe)` | Where the hips are when shins and thighs lean like this |
| `feet((half, y), toe)` | Both feet flat on the floor, the knees follow |
| `leg(s, ankle, pole, turn)` | One leg: ankle at a point, knee towards `pole` |
| `shrug(up, back, lean)` | Shoulder blades |
| `turn(bone, axis, degrees)` | Turns one bone and everything on it |
| `hold(s, at, axis, up, pole, follow)` | Closes a hand around a bar at a point, the elbow goes towards `pole` |
| `arm(s, d, e, axis)` | An arm from two directions, with a dumbbell in the hand |
| `plant(s, wrist, forward, pole)` | A flat hand on a surface |
| `torso()` | The points of the skin without the arms, to find out where a bar or a pad touches |
| `empty(name)` | A root for equipment that moves: set `self.moving[name].matrix_world` in the pose |
| `rod`, `box`, `rubber_disc`, `part` | Shapes. Materials: `steel`, `rubber`, `pad`, `frame`, `cable`, `accent` |
| `barbell`, `dumbbell`, `flat_bench`, `tower`, `column`, `exercise_mat`, `seat_pad` | Finished equipment |

### Exercises that go round

Most movements go back the way they came. Where they do not, as in walking or a burpee, `p` runs once through the whole round and `manner.py` says `round='even'`. The last pose must then be the first one again. `keys=49` in the entry gives such a movement enough key poses. For somebody who walks, `_lane` lays a mat whose lines pass below the feet; `build_carrydb` shows how.

### Weights that swing

A weight that is thrown cannot be posed by eye. `momentum.py` works the kettlebell swing out from gravity, the weight of every part of the body and what the joints may push. It looks for the movement that obeys those rules best and writes it to `momentum.json`, which `pose_kbswing` reads. Run `python source/momentum.py` after you have changed a rule there (needs `pip install scipy`).

### Machines that pass through themselves

`source/collisions.py` reads the finished files and measures every moving piece of equipment against every other at 192 moments of a repetition, and the cables against the body as well. It knows a hub or a stack on its rods, because those stay in one place for the whole repetition. Everything else that overlaps is a fault:

```
$ python source/collisions.py machine-reverse-fly
machine-reverse-fly: frame 5x7x162 in rubber 4x4x17 (moves): 18 mm at 0.82, 25 % of the time, at -0.20 -0.65 0.98
```

Here the grip of the reverse fly went through the upright of its own tower. The script needs `pip install scipy numba` and takes about six minutes for all exercises on four cores. It does not look at hands and pads, and it does not say whether a movement looks right.

### What to watch for

- Work from the lengths of the limbs and from the skin, not from fixed coordinates. Where a bar touches the chest, for example, `build_bench` asks the skin.
- A repetition has 48 moments. A limb that turns more than about 40 degrees from one to the next comes apart at the joint in between.
- Nothing may be further than 3 m from the origin, and the equipment of one exercise can have 65,536 corners at most.
- A movement with many parts can ask for more key poses with `keys=25` in its entry.
- A helper needs a name that no other module uses, because all modules end up in one class.
- Look at the whole movement from the front, the side and behind. Right angles alone do not make it look right.

## Licence of the code

Everything in `source/` that is code is under the [GNU GPL, version 3 or later](../source/LICENSE), because Blender asks this of [scripts that use its Python interface](https://www.blender.org/about/license/). So if you publish programs of your own that build on these, they need the same licence. It does not extend to what the scripts produce or to the player, which stays MIT. A motion that you build yourself is yours; the figure that performs it stays under CC BY 4.0, so name the source.
