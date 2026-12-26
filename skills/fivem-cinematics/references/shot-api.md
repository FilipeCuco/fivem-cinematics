# Writing a film for cinekit

A film is a Lua file in `cinekit/films/` that returns a table. It is read again every time it is played: change, play, look. No restart.

```lua
return {
  fps = 60,                 -- of the recording
  bpm = 120,                -- of the music; lengths are given in beats
  handles = 0.22,           -- seconds filmed more than needed
  origin = { x = , y = , z = , h = },     -- the space of the film
  player = { -15.5, 8.0, 1.0 },           -- where the player waits unseen
  order = { 'a', 'b' },
  shots = { a = { ... }, b = { ... } },
}
```

**The space of the film.** All places are x to the right and y ahead, in metres, seen by somebody who stands at `origin` and faces `h`. Put the origin at what the film is about (a door, a machine), facing it, with z of the ground. Then a shot written for one place works at another: only the origin changes.

**The player** waits invisible and frozen. The world is only loaded around them, so choose a spot within 40 m, on solid ground, outside every picture.

## A shot

| Field | Meaning |
| --- | --- |
| `beats` or `seconds` | length in the film |
| `slow` | slow motion while filming, 4 if left out. 8 for fast moves, 12 for a car past the lens |
| `set = function(k)` | builds the scene in the dark; may wait and load |
| `warm` | seconds the scene already runs before the black opens (0.4) |
| `from` | the vehicles are at this second of their way when the shot opens |
| `at = { { second, function(k) end }, ... }` | events; negative = before the black opens |
| `cam = { { t, ex, ey, ez, ax, ay, az, fov, roll }, ... }` | keys: where the camera is, what it looks at |
| `see = function(k, t) return eye, aim, fov, roll end` | instead of `cam`, for a camera on a vehicle |
| `hand`, `jolt = { t, strength }`, `depth`, `focus` | see camera.md |
| `tick = function(k, t)` | once a picture, for example a light that flickers |
| `after = function(k)` | in the dark, after the shot |

## The kit

People: `k.ped(id, model, x, y, turn, { clip, scenario, weapon, dress, phase, calm })` puts somebody on a mark, also again. Model `'me'` is a copy of the player's own character. `k.play(id, clip, { phase, flag })`, clip is a short name (`listen crossed guard look call text film smoke cheer hands kneel cower fix atm`) or `{ dictionary, clip }`. `k.go(id, x, y, speed, turn)` 1 walks, 2 runs, 3 sprints. `k.look`, `k.turn`, `k.aim(id, x, y, z)`, `k.sit(id, car, seat)`, `k.out(id)`, `k.hold(id, model, bone, place, turn)`, `k.gone(id, ...)`.

Vehicles: `k.car(id, model, { x, y, turn, colour, neon, plate, tint, lights, siren, dress })`, `k.park`, `k.door(id, n, open)`, `k.driver(id, model)`, `k.way(id, keys, { driver, steer, brake, rest })`, `k.on(id, right, ahead, up)`, `k.tyres(id, size)`, `k.nocar(id)` takes the vehicle away with everybody in it.

Set: `k.prop(id, model, x, y, turn, z)`, `k.lamp(x, y, z, { r, g, b }, range, power)`, `k.nolamps()`, `k.day({ hour, weather, rain, crowd, traffic })`, `k.clear()` empties the set for a new scene.

Effects: `k.fx(asset, name, x, y, z, size)` runs until `k.nofx()`, `k.asset(name)` then `k.puff(asset, name, x, y, z, size)` for short ones, `k.blast(x, y, z, kind)` without damage, `k.heat(true)`.

Words in the world: `k.words(id, { text, x, y, z, size, turn, colour, glow, glowColour, font })`; size is the height of the letters in metres. They stand on their point, are hidden by what is before them, and face whoever looks along y. `k.nowords()` takes them all away.

Other: `k.place(x, y, z)` gives world coordinates, `k.entity(id)` the entity for any native, `k.wait(seconds)`, `k.player(true)` shows the player for a shot.

All natives of FiveM can be used in a film as well.

## Filming a script's own animations

The product should do its real animation. In order of preference:

1. An **export or event** the script already has.
2. Its **animation dictionary** on a ped of the film: `k.play('worker', { 'my_script@repair', 'weld' })`.
3. The **player themselves** in the shot: `k.player(true)`, then trigger the script. Wait for the moment with a condition, not with a guessed time, and film several shots during one long action.
4. A small **temporary hook** in the script. Keep the original file, take the hook out afterwards, compare.

Everything a script shows on its own screens (menus, gauges) is recorded too, because the game capture sees the whole window. Let it run by itself and film it large: it is the most honest shot of the film.

## Playing

`/cine <film>`, `/cine <film> a,b,c`, `/cine <film> all 1` (rehearsal at normal speed), `/cine stop`. Mistakes in a film are named with file and line in `out/last.json` and in the console (F8); the rest of the film goes on.
