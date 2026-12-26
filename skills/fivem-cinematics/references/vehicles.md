# Vehicles that really drive

## Why not simply set the place

The obvious way is to set the place of the vehicle in every picture. Measured on a straight road at 15 m/s:

| Way of moving | wheels turn | should turn |
| --- | --- | --- |
| place set every picture | 21.7 rad/s | 43.5 |
| place set, with a driver | 21.7 rad/s | 43.5 |
| only speed given, physics on | 43.2 rad/s | 43.5 |

With the place set, wheels stand or slide, the springs do not work, and any lean you add pushes wheels into the ground. People see it at once.

`k.way` therefore leaves the car to the physics of the game: gravity on, somebody at the wheel (**without a driver the game locks the wheels**), and in every picture it only gives the speed and the turning rate that lead to the next point of the way. The car keeps its way to a millimetre, wheels roll at 91 to 100 % of what they should, and it leans, dives and shakes by itself. The same way comes out the same in slow motion.

## Writing a way

```lua
-- { second, x, y, turn }; turn is the heading of the car, added to that of the origin
local WAY = {
  { 0.00, 38.0, 25.5, 138.0 }, { 0.75, 26.0, 12.2, 138.0 }, { 1.49, 14.0, -1.1, 137.0 },   -- 24 m/s down the lane
  { 2.02,  7.9, -6.7, 112.0 }, { 2.45,  4.5, -8.5,  82.0 },                                  -- the nose turns faster than the way: a slide
  { 2.90,  3.3, -8.8,  93.0 }, { 3.40,  3.2, -8.8,  95.0 }, { 6.00, 3.2, -8.8, 95.0 },     -- swings back, stands
}
k.way('car', WAY, { driver = 'a_m_y_business_02', steer = { { 0, 0 }, { 1.8, 30 }, { 3, 0 } }, brake = 1.5, rest = true })
```

- A car that faces `turn` drives towards (-sin turn, cos turn). For a straight piece compute `turn` from the direction, or it slides sideways all the time.
- Speeds: city 12 to 14 m/s, a getaway 20 to 25. Braking from 24 m/s to a stop needs about 1.3 s and 15 m.
- A **slide**: let `turn` run ahead of the direction by 30 to 45 degrees, overshoot by 10, come back.
- Several shots use the **same way** with another `from`: the arrival from the kerb, from the side of the car and from the pavement is one drive.
- Keep about 1 m between the side of the car (half its width is about 1 m) and the camera.
- `k.tyres(car, 0.45)` for smoke. Above 0.6 it becomes a brown cloud.

## What goes wrong

- **Two vehicles that begin at the same point** explode apart. For a second car shift the whole way in time *and* let it begin further back.
- **Something small on the road** (a door that was blown off, a cone) throws a fast car into the air. Clear the road; the kit also limits the upward speed.
- **Waiting cars** need a driver too, or they are dark and empty: `k.driver(id)`.
- A car that was hit or shot at keeps broken windows: `k.car` repairs it every time.
- The ground has to be loaded where the way runs. The kit waits for it and writes a note when it does not come: then the player waits too far away (`film.player`).
