# Contributing

Thank you for wanting to share what you know. Knowledge counts here as much as code: one honest line in the pitfalls saves other people hours.

## What helps most

| You have | Where it goes |
| --- | --- |
| a problem you solved (symptom, cause, cure) | a line in `skills/fivem-cinematics/references/pitfalls.md` |
| a camera position, a light, a rule of staging that works | `camera.md`, `story-and-staging.md` |
| a sound | a function with `@sound` in `scripts/sounds.py`; it appears in `mix.py` by itself |
| a moving graphic | a kind in `assets/overlays/overlay.html` |
| a look for the picture | `look()` in `scripts/cut.py` |
| a function for the set | `client/stage.lua`, as `K.name`, and a line in `shot-api.md` |
| a film others can learn from | `assets/cinekit/films/<name>.lua`, on the original map and with original models only |

No code? Open an issue with the template "Something I learnt".

## Rules that keep it useful

1. **Say how you know it.** Measured, seen in a film, or a guess. "Wheels turn at 21.7 rad/s, should be 43.5" is worth more than "wheels are broken".
2. **Explain why**, not only what. Claude and people both do better with reasons than with orders.
3. **Your own work only.** No code from paid or leaked scripts, no decompiled resources, no shots rebuilt from somebody's film, no music, no game files.
4. **No private data**: names, addresses, keys, paths of your computer, player identifiers.
5. **Safe by default.** Nothing that listens, downloads or runs code from outside without being asked. Files that start something stay behind `cinekit_files`.
6. **No framework needed.** cinekit works on an empty server. Things for ESX, QBCore or Qbox belong in a film or in the documentation.
7. Keep `SKILL.md` below 500 lines. Details go into `references/`.

## Trying your change

```
python tests/test_pipeline.py          # the whole way without the game; needs ffmpeg and numpy
lua5.4 tests/curve.lua                 # camera curves
python tests/check_repo.py             # links, front matter, versions, private paths
```

Test cases for the skill itself are in `skills/fivem-cinematics/evals`, in the format of `claude plugin eval`. They cost tokens; run them when you change `SKILL.md` or a reference.

Changes in `client/` or in a film have to be seen in the game: play `/cine example`, and put a picture or a few seconds into the pull request. Say what you have **not** tried.

## Pull requests

Small ones, one subject each. Write in plain English; perfect grammar is not needed. By sending a change you agree that it is published under the MIT license.

Add a line to `CHANGELOG.md` under "Unreleased".
