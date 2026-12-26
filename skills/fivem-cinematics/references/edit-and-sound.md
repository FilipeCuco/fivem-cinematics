# Cut, sound, words

## Why slow motion

A shot with `slow = 8` runs at an eighth of its speed and is recorded at 60 pictures a second. `cut.py` makes one picture of the film from the mean of 8 recorded ones. That gives what a real camera gives: motion blur of the right length, and a movement without steps. A film recorded at normal speed has neither, and a blur filter does not replace it.

If single copies can be seen in the blur instead of a smooth streak, the shot was too fast for its `slow`: film it again at 12.

## The cut

Start from `assets/edit.example.json`. Everything is counted in beats.

- Put the **drop of the song on the strongest moment**, and count the rest backwards from there. In `sound.json`, `from_beat` = beat of the drop in the song minus beat of the drop in the film.
- `skip` leaves out pictures at the beginning of a take: shift until the best moment lies inside, and the action is already going on at the cut.
- Cut **into** movement, not after it.
- `bright`: night 1.2 to 1.5, black figures up to 1.9, day in the shade 1.2 to 1.35. The check prints the light of every shot; keep neighbours within about 30.
- `look`: `night`, `day`, `plain`, `cctv`, `heat`, `phone`.
- `crop` 1.08 cuts off the picture counter and the mark of FiveM at the upper edge. Keep important things out of the outer 5 %.
- No black bars. They cost picture and are widely disliked in showcase videos.

A second run only renders changed shots. `--draft` for looking.

## Overlays

`assets/overlays.example.json`, then `node scripts/overlays.mjs overlays.json ov`. Kinds: `label` (42 pictures, then still), `end` (90), `cctv`, `drone`, `phone`, `flash` (16). In `edit.json`: `{ "frames": "ov/<id>/%04d.png", "count": 42, "beats": [34, 42], "fade": 8 }`.

- One accent colour in the whole film, also in the light.
- A label stands through the whole part it names, below on the left, two to four words plus one small line. It must not lie on something that matters.
- `phone` goes with the look `phone`; `drone` with `heat`; `flash` on the first 16 pictures of a blast.
- For `drone` the box is `[centre x, centre y, width, height, moves x, moves y a picture]` in the finished picture of 1920 x 1080; read it from a draft.

## Sound

The game is silent while its window is in the background, and in slow motion its sound is useless. `scripts/sounds.py` makes sounds in code; `python scripts/sounds.py folder` writes them all for listening.

- **Every cut and every visible action has a sound**, most of them quiet. Two or three loud ones in the whole film.
- A sound lies on the picture that shows it: the pass of a car on the picture in which it fills the lens (`at`).
- One beat before the drop take almost everything away and let a `riser` breathe in.
- Pan follows the picture.

`scripts/mix.py sound.json mix.wav` also writes `mix_no_music.wav` and `mix_no_voice.wav`. Music is named by the user or free to use; say what may happen with a commercial song.

## Narration

`cd scripts/voice && npm install` once, then `node speak.mjs narration.json voice`. Kokoro runs on the computer itself; the first run downloads the model.

- Write for the ear: 3 to 9 words a line, a full stop between thoughts. It says what the picture does **not** show ("He is never late"), never what it shows.
- 8 to 12 lines for 40 seconds, and silence before and on the drop.
- Names as they sound: "North Star", "A T M".
- `mix.py` lowers music and sounds under the voice and prints how far the voice stands above the rest. Below 4 dB it is hard to understand: move the line, or lower the sounds there.

You cannot hear the result. Tell the user the measured levels and ask them to listen for sounds that seem false or too loud.
