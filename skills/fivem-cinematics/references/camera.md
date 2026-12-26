# Camera and light

## Positions that work

Heights and distances in metres, lens as `fov` in degrees (vertical, as the game counts).

| Shot | Camera | Lens | Notes |
| --- | --- | --- | --- |
| past the lens | 0.35 to 0.45 high, 1 m beside the way of the car | 50 to 60 | stands still, turns a little; `slow = 12` |
| side of the car | `k.on(car, 1.45, -1.15, 0.28)` looks at `k.on(car, 0.72, 4.0, 0.22)` | 70 | the car fills one side, the street rushes on the other |
| over the shoulder | 1.4 to 1.6 high, 2 m behind somebody | 50 to 56 | person at one edge, event at the other: 25 degrees or more between them, or they cover each other |
| with a group | starts behind them, ends 2 m further | 62 to 66 | `hand = 1.7` |
| security camera | 3.4 to 3.6 high, in a corner, nearly still | 62 to 66 | `hand = 0`, look `cctv` |
| drone | 15 m high and 15 m away | 44 to 46 | look `heat`, two takes |
| phone | eye height, 3 to 5 m | 35 to 47 | `hand = 2.4`; what matters in the middle third |
| detail of hands | 0.6 to 1 m away | 33 to 42 | `depth = 0.35`, one beat |
| wide with something near | 0.4 to 0.7 high, cone or wheel or shoulder close by | 60 to 74 | tilt 3 to 9 degrees |
| title in the street | starts near, falls back quickly, then drifts | 74 to 60 | something passes between lens and letters |
| the last picture | from eye level up and away over 5 s | 50 | end card on top |

## Movement

- **One move a shot.** Two to four keys: where it begins, where it is after a third, where it ends. The curve does the rest.
- The camera is **already moving when the shot opens and still moving when it ends**. A move that starts and stops inside a shot of one second looks like a robot. (`warm` runs the scene before the black opens.)
- Fast at the beginning and slow afterwards for arrivals and titles (keys at 0.0, 0.45, 2.7). Do not brake every shot like that: a film full of braking flights feels mechanical.
- `hand` adds breathing: 0.3 for details, 0.5 to 0.9 normal, 1.5 to 2.5 running or a phone. Zero only for cameras that are screwed to a wall.
- `jolt = { second, strength }` when a car passes (1 to 2) or something explodes (4).
- **Something close to the lens gives speed**: kerb, wheel, pole, shoulder. The same move without it seems slow.
- No whips, light leaks or zooms as transitions. If a cut needs hiding, let a car or a body pass the lens.

Before filming, check the way of the camera: awnings, poles and hydrants stand exactly where the good position would be. Look at the beginning, the middle and the end of every shot in the rehearsal.

## Depth of field

`depth` is how many metres stay sharp before and behind what the camera looks at. 0.35 for a hand, 0.8 for a face, 2.5 for a person in a street. Leave it out for wide shots; everything out of focus looks like a toy.

## Light

The game at night is darker than a film may be, and black clothes at night are invisible.

- 4 to 6 lamps for a corner: the source in the picture (sign, door), a cool fill from the street, a warm one from the other side, one where faces are.
- `power` 1 to 3. Coloured light above 2 swallows every other colour; a white machine becomes a pink one.
- For a detail change the lamps completely: one cool, one warm, near.
- Whatever is dark in front of dark needs a light edge or a light ground behind it.
- By day the side of a building without sun is dark: choose the hour for the side that is filmed, or raise `bright` in the cut (1.2 to 1.35).
- After a change of weather wait some seconds before filming; the clouds move, and the light jumps in the middle of the shot.
