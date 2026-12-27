# Liftyde 3D Gym Exercises

A 3D figure that performs 30 strength exercises in the browser. You can turn it, slow it down and see which muscles work. It is drawn with plain WebGL2: no dependencies and no build step.

**[Try the demo](https://alexseipel.github.io/liftyde-3d-gym-exercises/)**

![The figure doing a squat, a pull-up and a bench press, one in each look](docs/figure.webp)

Working muscles are orange, helping ones pale orange. The figure breathes, keeps its feet on the floor and its hands on the bar, and no two repetitions take exactly the same time.

## Quick start

Copy `src/` and `data/` into your site.

```html
<canvas style="width: 400px; height: 500px"></canvas>
<script type="module">
  import { Player } from './src/player.js';

  const canvas = document.querySelector('canvas');
  await Player.create(canvas, { exercise: 'barbell-squat' });
</script>
```

Modules and data need a web server; opening the file directly does not work. To see the demo page on your computer, run `npm start` (it uses Python's web server) and open http://localhost:8080.

## Player

```js
const player = await Player.create(canvas, { data: '/figure/data/', exercise: 'pull-up', look: 'outline', dark: true });

await player.show('barbell-deadlift');
player.speed = 0.35;
player.pause();
player.seek(0.5);
```

| Option and property | Default | |
|---|---|---|
| `look` | `'mirror'` | `'mirror'`, `'outline'` or `'contour'` |
| `dark` | `false` | Colours for a dark page |
| `ground` | `#f2f1ec`, dark `#0b0c19` | Background as `#rrggbb` |
| `speed` | `1` | |
| `zoom` | `1` | Above 1 is closer |
| `azimuth`, `elevation` | `0` | Degrees, added to the exercise's own camera |
| `tide` | `0.5` | Contour look: how high the blue rises, 0 to 1 |

Only for `Player.create`:

| Option | Default | |
|---|---|---|
| `data` | `'data/'` | Address of the data folder, with a slash at the end |
| `exercise` | none | What to show first |
| `autoplay` | `true` | `false` if the visitor asked for less motion |
| `onframe` | none | Called after every picture with `{ u, rep, exercise }`, where `u` is the moment of the rep from 0 to 1 |

Methods: `show(id)`, `play()`, `pause()`, `seek(u)`, `draw()`, `destroy()`. `player.exercises` lists all exercises with their names, equipment and muscles.

If you have your own clock, use `Figure` from `src/figure.js`. It draws one moment at a time and does nothing by itself.

## Exercises

| Exercise | Id | Equipment | Built from |
|---|---|---|---|
| Squat | `barbell-squat` | Barbell | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/11/back-squat/), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC10987311/) |
| Deadlift | `barbell-deadlift` | Barbell | [stronglifts.com](https://stronglifts.com/deadlift/), [Escamilla et al.](https://ojs.ub.uni-konstanz.de/cpa/article/view/3819/3538), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC12148905/) |
| Bench press | `barbell-bench-press` | Barbell | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/5/chest-press/), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC11224528/) |
| Overhead press | `barbell-overhead-press` | Barbell | [stronglifts.com](https://stronglifts.com/overhead-press/), [StrengthLog](https://www.strengthlog.com/shoulder-exercises/) |
| Pull-up | `pull-up` | Bodyweight | [StrengthLog](https://www.strengthlog.com/pull-up/) |
| Bent-over row | `barbell-row` | Barbell | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/12/bent-over-row/), [StrengthLog](https://www.strengthlog.com/barbell-exercises/) |
| Hip thrust | `barbell-hip-thrust` | Barbell | [StrengthLog](https://www.strengthlog.com/barbell-exercises/), [StrengthLog](https://www.strengthlog.com/hip-exercises/) |
| Romanian deadlift | `barbell-romanian-deadlift` | Barbell | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/317/romanian-deadlift/), [StrengthLog](https://www.strengthlog.com/hamstring-exercises/) |
| Push-up | `push-up` | Bodyweight | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/41/push-up/), [StrengthLog](https://www.strengthlog.com/best-bodyweight-exercises/) |
| Dip | `dip` | Bodyweight | [StrengthLog](https://www.strengthlog.com/best-bodyweight-exercises/), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC9603242/) |
| Bench press | `dumbbell-bench-press` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/19/chest-press/), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC11224528/) |
| Plank | `plank` | Bodyweight | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/32/front-plank/), [StrengthLog](https://www.strengthlog.com/ab-exercises/) |
| Lunge | `dumbbell-lunge` | Dumbbells | [StrengthLog](https://www.strengthlog.com/hip-exercises/) |
| Bulgarian split squat | `dumbbell-bulgarian-split-squat` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/366/bulgarian-split-squat/) |
| Leg press | `leg-press` | Machine | [StrengthLog](https://www.strengthlog.com/best-machine-exercises/), [ACE](https://www.acefitness.org/resources/everyone/exercise-library/154/seated-leg-press/) |
| Leg extension | `leg-extension` | Machine | [StrengthLog](https://www.strengthlog.com/best-machine-exercises/) |
| Seated leg curl | `seated-leg-curl` | Machine | [StrengthLog](https://www.strengthlog.com/best-machine-exercises/), [StrengthLog](https://www.strengthlog.com/hamstring-exercises/) |
| Standing calf raise | `standing-calf-raise` | Machine | [StrengthLog](https://www.strengthlog.com/calf-exercises/) |
| Incline bench press | `dumbbell-incline-bench-press` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/25/incline-chest-press/), [MDPI](https://www.mdpi.com/1660-4601/17/19/7339) |
| Fly | `cable-fly` | Cable | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/160/standing-chest-fly/), [StrengthLog](https://www.strengthlog.com/best-cable-exercises/) |
| Shoulder press | `dumbbell-shoulder-press` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/45/seated-overhead-press/), [StrengthLog](https://www.strengthlog.com/shoulder-exercises/) |
| Lateral raise | `dumbbell-lateral-raise` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/26/lateral-raise/), [StrengthLog](https://www.strengthlog.com/shoulder-exercises/) |
| Face pull | `cable-face-pull` | Cable | [StrengthLog](https://www.strengthlog.com/shoulder-exercises/), [StrengthLog](https://www.strengthlog.com/best-cable-exercises/) |
| Lat pulldown | `lat-pulldown` | Cable | [StrengthLog](https://www.strengthlog.com/lat-pulldown-with-pronated-grip/), [StrengthLog](https://www.strengthlog.com/best-cable-exercises/) |
| Seated row | `seated-cable-row` | Cable | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/48/seated-row/), [StrengthLog](https://www.strengthlog.com/best-cable-exercises/) |
| One-arm row | `dumbbell-row` | Dumbbell | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/126/single-arm-row/), [exrx.net](https://exrx.net/WeightExercises/BackGeneral/DBBentOverRow) |
| Biceps curl | `dumbbell-curl` | Dumbbells | [StrengthLog](https://www.strengthlog.com/biceps-exercises/) |
| Hammer curl | `dumbbell-hammer-curl` | Dumbbells | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/10/hammer-curl/), [StrengthLog](https://www.strengthlog.com/biceps-exercises/) |
| Triceps pushdown | `triceps-pushdown` | Cable | [ACE](https://www.acefitness.org/resources/everyone/exercise-library/3/triceps-pressdown/), [StrengthLog](https://www.strengthlog.com/tricep-exercises/) |
| Hanging leg raise | `hanging-leg-raise` | Bodyweight | [StrengthLog](https://www.strengthlog.com/ab-exercises/) |

The motions were built from these guides and studies, and angles and distances were measured on the figure. No person was recorded and no trainer has reviewed them. They show how an exercise looks; they are not training or medical advice.

## Size

The figure is 1.2 MB and is loaded once. An exercise adds about 120 KB. The body has 61,000 triangles.

## Use the data elsewhere

[docs/FORMAT.md](docs/FORMAT.md) describes the files, so you can read them in another engine.

## Make your own exercise

Every motion is a short Python program, not a recording. `source/` holds the programs of all 30 exercises and the scripts that turn them into the files in `data/`:

```sh
pip install -r source/requirements.txt
python source/build.py barbell-squat
```

[docs/BUILD.md](docs/BUILD.md) explains the way from code to animation and builds a new exercise step by step.

## Licence

- **Code** (`src/`, `demo/*.js`, `demo/*.css`, `index.html`): [MIT](LICENSE)
- **Code that builds the animations** (`source/`): [GPL 3 or later](source/LICENSE), because it uses Blender's Python interface. The player and the data do not depend on it
- **Figure, motions, equipment and pictures** (`data/`, `source/figure.blend`, `source/skeleton.json`, `demo/thumbs/`, `docs/figure.webp`, `docs/social.jpg`): [CC BY 4.0](LICENSE-ASSETS.txt). You may use and change them, also commercially, if you name the source:

  > 3D figure by [Liftyde](https://liftyde.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

- **Fonts of the demo page** (`demo/fonts/`): Anybody and Instrument Sans, SIL Open Font License

The name Liftyde is not part of these licences.

## Where it comes from

The figure was made for [Liftyde](https://liftyde.com), an AI strength coach for iPhone that is in closed beta. Body, equipment, motions and player were made from scratch with the help of AI. Nothing comes from motion libraries or bought models.
