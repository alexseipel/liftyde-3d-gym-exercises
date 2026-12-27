# Liftyde 3D Gym Exercises

A 3D figure that performs 100 gym exercises in the browser. You can turn it, slow it down and see which muscles work. It is drawn with plain WebGL2: no dependencies and no build step.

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

100 of the best-known gym exercises: 21 with a barbell, 26 with dumbbells, 27 with your bodyweight, 16 on machines and 10 on cables. **[See the list](docs/EXERCISES.md)** with all ids and the sources of every motion. In code, `player.exercises` has the same.

The motions were built from published guides and studies, and angles and distances were measured on the figure. No person was recorded and no trainer has reviewed them. They show how an exercise looks; they are not training or medical advice.

## Size

The figure is 1.2 MB and is loaded once. An exercise adds about 110 KB. The body has 61,000 triangles.

## Use the data elsewhere

[docs/FORMAT.md](docs/FORMAT.md) describes the files, so you can read them in another engine.

## Make your own exercise, or fix one

This library is meant to grow. [CONTRIBUTING.md](CONTRIBUTING.md) says how to report a motion that looks wrong, fix it, or add an exercise that is missing.

Every motion is a short Python program, not a recording. `source/` holds the programs of all 100 exercises and the scripts that turn them into the files in `data/`:

```sh
pip install -r source/requirements.txt
python source/build.py barbell-squat
```

[docs/BUILD.md](docs/BUILD.md) explains the way from code to animation and builds a new exercise step by step.

## Licence

- **Code** (`src/`, `tools/`, `demo/*.js`, `demo/*.css`, `index.html`): [MIT](LICENSE)
- **Code that builds the animations** (`source/`): [GPL 3 or later](source/LICENSE), because it uses Blender's Python interface. The player and the data do not depend on it
- **Figure, motions, equipment and pictures** (`data/`, `source/figure.blend`, `source/skeleton.json`, `demo/thumbs/`, `docs/figure.webp`, `docs/social.jpg`): [CC BY 4.0](LICENSE-ASSETS.txt). You may use and change them, also commercially, if you name the source:

  > 3D figure by [Liftyde](https://liftyde.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

- **Fonts of the demo page** (`demo/fonts/`): Anybody and Instrument Sans, SIL Open Font License

The name Liftyde is not part of these licences.

## Where it comes from

The figure was made for [Liftyde](https://liftyde.com), an AI strength coach for iPhone that is in closed beta. Body, equipment, motions and player were made from scratch with the help of AI. Nothing comes from motion libraries or bought models.
