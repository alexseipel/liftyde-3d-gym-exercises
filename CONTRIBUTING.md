# Contributing

This is meant to become a library that everybody can use and improve. Three things help most: telling us what looks wrong, fixing it, and adding exercises that are missing. Stretches and mobility drills have none at all yet, and there is little with a kettlebell.

## Report something that looks wrong

[Open an issue](https://github.com/alexseipel/liftyde-3d-gym-exercises/issues/new) with

- the id of the exercise, for example `barbell-squat` (it is in the address of the [demo](https://alexseipel.github.io/liftyde-3d-gym-exercises/#barbell-squat)),
- what is wrong and when: "at the bottom the heels lift off",
- a screenshot, if it shows the problem,
- for questions of form, a guide or study that shows how it should be.

You do not have to know how to code for this. If you coach people, your eye is especially welcome: no trainer has reviewed these motions yet.

## Set up

You need Python 3.13. Blender comes as a Python package, and the player needs no build step.

```sh
git clone https://github.com/alexseipel/liftyde-3d-gym-exercises
cd liftyde-3d-gym-exercises
python3.13 -m venv .venv
.venv/bin/pip install -r source/requirements.txt
npm start                          # the demo on http://localhost:8080
```

## Fix an exercise

1. Search `source/exercises/` for its id. The entry you find starts with the exercise's key, such as `'squat'`. `build_squat` makes its equipment, `pose_squat` puts the body in place.
2. Change the code. How the body goes along with the movement, such as breathing or a head that follows, is in `source/manner.py`.
3. Build it and look at it from the front, the side and behind, also slowly:

   ```sh
   .venv/bin/python source/build.py barbell-squat
   ```

   Then reload http://localhost:8080/#barbell-squat.
4. Let the computer look for equipment that passes through equipment and for cables that pass through the body (needs `pip install scipy numba`):

   ```sh
   .venv/bin/python source/collisions.py barbell-squat
   ```

5. If you changed something that other exercises use as well, find out which ones are different now, and build and look at those too:

   ```sh
   .venv/bin/python source/build.py --all --check
   ```

   On another processor or system, exercises can be called different that you never touched, because of the last digit. Run the check once before your change to know which.

## Add an exercise

1. See whether it is in [the list](docs/EXERCISES.md) or somebody is already working on it in the [issues](https://github.com/alexseipel/liftyde-3d-gym-exercises/issues). If not, open an issue so that nobody does it twice.
2. Follow [Make your own exercise](docs/BUILD.md#make-your-own-exercise). It builds one from the first line to the finished animation. Often the quickest way is to start from a similar exercise.
3. Name it like the others: equipment first where the exercise exists with several (`dumbbell-curl`, `barbell-curl`), otherwise just the name (`plank`). Small letters, hyphens, singular.
4. Look at it in the demo with both figures, the man and the woman, and make their small pictures (needs [Playwright](https://playwright.dev)):

   ```sh
   node tools/thumbs.cjs your-exercise
   ```
5. Add a row with your sources to [docs/EXERCISES.md](docs/EXERCISES.md).

### What a motion needs

- **A source.** Build it from at least one published guide or study and link it.
- **Your own work.** Do not trace videos, and do not bring in motion capture or models from elsewhere, not even free ones. That way the licence stays simple for everybody. AI may help, as it did here, as long as you have checked the result yourself.
- **Contact.** Feet stay on the floor, hands on the bar, and nothing goes through the body or through a machine.
- **A calm rhythm.** Nothing bounces, and the end of a repetition runs into the next one without a jump.
- **One exercise as people do it.** Common form, no extreme depth or load.

## Change the player

`src/` has no dependencies, and it should stay that way. Try your change in Chrome, Safari and Firefox if you can, and say in the pull request which ones you used. If the data format changes, [docs/FORMAT.md](docs/FORMAT.md) changes with it.

## Send a pull request

Keep it to one exercise or one topic. Include

- the code in `source/`,
- the files that `build.py` wrote for this exercise: `data/<id>.bin.gz` and its line in `data/index.json`,
- for a new exercise, the pictures in `demo/thumbs/` and `demo/thumbs/woman/` and the row in `docs/EXERCISES.md`,
- a screenshot or a short recording in the description.

Please leave out files of exercises you did not mean to change.

## Licence of your contribution

You keep the rights to your work and publish it under the licence that already applies to that part: MIT for the player and the tools, GPL 3 or later for `source/`, CC BY 4.0 for motions, equipment and pictures. By sending a pull request you confirm that you may do so.
