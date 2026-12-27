# Data format

`data/index.json` describes everything. The numbers themselves are in binary files: `figure.bin.gz` holds the body and the shoes of the man, `figure-woman.bin.gz` those of the woman, and each exercise has a file of its own with its motion and its equipment. These files are packed with gzip, so unpack them first (`gunzip`, or `DecompressionStream` in a browser).

All binary numbers are little-endian. An entry under `arrays` is `[first byte, number of values]` in the unpacked file, and every array starts at a multiple of four. Lengths are in metres. The floor is at z = 0, z points up and the figure looks towards negative y. Its left side is at positive x.

## index.json

| Field | Meaning |
|---|---|
| `moments` | Moments stored per repetition (48) |
| `muscles` | Names of the muscle areas. The position in the list is the number used in the array `muscle`; 0 means no muscle |
| `figure` | The man: file, number of joints (53) and arrays of the body |
| `woman` | The same for the woman. Her joints are where his are, so all exercises fit both |
| `exercises` | One entry per exercise, by id |

An exercise:

| Field | Meaning |
|---|---|
| `name`, `equipment` | For people |
| `working`, `helping` | Muscle areas to colour strongly and faintly |
| `seconds` | Length of one repetition |
| `tempo` | The parts of the repetition as `[seconds, goal]`. Goal 1 is the far end of the movement, 0 the start |
| `file`, `arrays` | Where the motion and the equipment are |
| `joints`, `cables` | Number of joints in this file: the 53 of the body, then moving equipment, then `cables` stretching ones at the end |
| `parts` | Pieces of the equipment: the joint they hang on (-1: they stand still), a material, and the first index and number of indices |
| `camera` | `azimuth` and `elevation` in degrees around `target`, `distance` in metres, `lens` in millimetres (the picture is 24 mm high) |
| `feet` | Where the feet stand, as x and y |
| `progress`, `breath`, `effort` | 48 values from 0 to 1: how far along the movement, how full the lungs, how hard the muscles pull. In movements that go round, such as walking, jumping, the burpee or the kettlebell swing, the way back is not the way there reversed: the same `progress` can be two different poses |
| `breathDepth` | How much of the breath shows, 0 to 1 |

## Binary arrays

| Array | Type | Per item | Real value |
|---|---|---|---|
| `position`, `shoePosition` | int16 | 3 | value / 32767 × 2 |
| `gearPosition` | int16 | 3 | value / 32767 × 3 |
| `normal`, `shoeNormal`, `gearNormal` | int8 | 4 | value / 127, the fourth is empty |
| `joint` | uint8 | 4 | joints that move this vertex |
| `weight` | uint8 | 4 | value / 255 |
| `muscle` | uint8 | 1 | muscle area |
| `edge` | int8 | 1 | distance to the edge of the muscle, positive inside; 127 is 3 cm or more |
| `shoeJoint` | uint8 | 1 | joint, plus 128 on the sole. The woman's hair is stored with the shoes and hangs on joint 6, the head |
| `index`, `shoeIndex`, `gearIndex` | uint16 | 3 | triangles |
| `rotation` | int16 | 48 × joints × 4 | value / 32767, quaternion w x y z |
| `translation` | int16 | 48 × joints × 3 | value / 32767 × 3 |
| `stretch` | int16 | 48 × cables | value / 32767 × 3, length along the cable's own z |

## Motion

The turns and shifts are absolute. They take a point straight from the resting pose to where it belongs: `turn(q, p) + t`. You do not need to walk through a skeleton. For cables, multiply the point's z by `stretch` first.

A repetition is a loop: moment 48 would be moment 0 again. The player joins the moments with a Catmull-Rom curve and makes the quaternions unit length afterwards. The skin is blended with dual quaternions; plain linear skinning works too, but shoulders and hips lose volume.

## Joints

| Number | Joint |
|---|---|
| 0 | Root, never moves the skin |
| 1 | Pelvis |
| 2, 3, 4 | Spine, from the bottom up |
| 5, 6 | Neck, head |
| 7, 8, 9, 10 | Left collarbone, upper arm, forearm, hand |
| 11 to 25 | Left fingers |
| 26, 27, 28, 29 | Right collarbone, upper arm, forearm, hand |
| 30 to 44 | Right fingers |
| 45, 46, 47, 48 | Left thigh, shin, foot, toes |
| 49, 50, 51, 52 | Right thigh, shin, foot, toes |

## Example

Python, the height of the barbell's centre through a squat:

```python
import gzip
import json
import numpy as np

exercise = json.load(open('data/index.json'))['exercises']['barbell-squat']
start, count = exercise['arrays']['translation']
numbers = gzip.open('data/' + exercise['file']).read()
shift = np.frombuffer(numbers, '<i2', count, offset=start) / 32767 * 3
print(shift.reshape(48, exercise['joints'], 3)[:, 53, 2].round(2))   # joint 53 is the barbell
```
