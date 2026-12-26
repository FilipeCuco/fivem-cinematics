# Story and staging

## One sentence, then beats

Write what happens in one sentence, with a person in it: *"A woman takes money from a machine, four men blow it up, and the next day she comes back."* The product is the place where it happens, not the subject of the sentence.

Then the beat list. At 120 bpm a beat is half a second; two beats are a normal shot, one beat a detail, four or five a title.

```
beat  shot        what is seen                                   camera                 sound
0-2   headlights  car out of the dark, past the lens             kerb, 40 cm, static    engine passes
2-4   customer    she takes money, calm                          shoulder height        quiet, machine
4-6   beside      at the side of the car, the corner comes       fixed to the car       wind
6-7   cash        the notes come out                             close                  small motor
7-9   stop        behind her the car slides to a stop, she turns over her shoulder      tyres
...
20    DROP        the blast lies on the drop of the song
```

What works:

- **Contrast**: fast and calm in turn (car, customer, car). Two loud shots in a row weaken each other.
- **The drop**: one beat of near silence before it, then the biggest moment of the film exactly on it.
- **Consequences**: night, then the morning after. It shows more features (repair, refill) and gives them a reason.
- **The same place and the same people** come back. That alone makes a row of shots into a film.
- **Features as verbs**: "REPAIR IT", "USE IT", one short line below. Not a list of features.
- **A place for the name**: in the street in the middle of the film, large; as an end card at the end.

40 to 60 seconds are enough for most scripts, with 45 to 60 shots.

## The cast, before any shot

Write a list like this and put it as a comment at the top of the film:

```
cu   customer    at the machine, takes money. Hears the car, turns, backs away; held on her knees; runs when they leave
sm   smoker      works in the shop, break at the door. Hands up on the spot, he is too near to run
f1 f2 friends    talk on the left pavement. Run round the corner, film from there
np   man         reads at the newspaper boxes. Ducks behind them
o1-3 strangers   wait at the crossing on the other side. Film, because they are far enough away
d    driver      stays at the wheel all the time
r1   the bag     plants the charge        r2  holds cu and the left side        r3  holds the right side
```

For every person: **why here, looking at what, doing what, what do they do when it happens**. Whoever has no answer is left out. Five people with a part look like more life than twenty who stand about.

Then **phases** (before, arrival, held, retreat, after) and one function for each that puts everybody on the marks of that phase. Every shot calls the function of its phase, so shots filmed in any order show the same moment:

```lua
local function held(k) ... end      -- called by cctv, hand, phone, drone
```

## What makes a place believable

- **Vehicles stand and drive in lanes**, in the direction of the lane, at the kerb or behind the stop line, with a driver and lights. Look at the street from straight above first (a camera 70 m up, looking down) and note the lanes in the space of the film.
- **Cover is cover**: people hide behind the car, not beside it. Guards look away from what they guard.
- **Tools and traces**: cones round the repair, the van at the kerb, the owner with crossed arms at his door.
- **Light has a source** in the picture: shop sign, street lamp, headlights, fire. Put lamps where the source is.
- **Continuity**: clothes, weather, wet street, open doors, things on the ground. After an explosion the wreck, the marks and the fire stay until the story clears them.
- **Traffic and crowds of the game are off** by default. They walk through the picture at the worst moment, and never twice in the same way.

## Common mistakes

| It looks like | Because | Instead |
| --- | --- | --- |
| "put together at random" | people were placed where the picture was empty | cast list, reasons, marks that stay |
| a catalogue | one feature after the other | a story in which they are needed |
| lifeless | the product alone, slow pushes | somebody uses it, others react |
| nervous | every shot loud and fast | loud and calm in turn |
| a copy | shots rebuilt from a reference | take the level, invent the story |
