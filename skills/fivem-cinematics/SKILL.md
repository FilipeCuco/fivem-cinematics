---
name: fivem-cinematics
description: Make professional cinematics, trailers and showcase videos inside FiveM / GTA V, from the idea to the finished mp4. Covers story and staging, camera moves, vehicles that really roll, in-world cameras (security camera, police drone with heat vision, live stream on a phone), 3D titles in the street, filming in slow motion with OBS for real motion blur, cutting on the beat with FFmpeg, sound effects made in code, narration, animated labels and end cards, and checking every picture. Includes a FiveM resource (cinekit) that plays films written as Lua files. Use it whenever somebody wants a trailer, promo, teaser, showcase, intro, montage or cinematic for a FiveM script, map, vehicle, clothing pack or server, wants to film or animate a scene in GTA V, or complains that their FiveM video looks robotic, stutters, has frozen or sinking wheels, random NPCs, or strange transitions, even if they never say "cinematic".
license: MIT
compatibility: Windows with FiveM and a development server; OBS Studio; FFmpeg; Python 3.10+ (numpy for sound); Node 22+ and a Chromium browser for overlays and narration.
---

# FiveM cinematics

A film is made in seven steps. The first two decide whether it is good; the others only whether it is clean. Most films that fail were filmed before anybody had written down a story.

| Step | What comes out | Read |
| --- | --- | --- |
| 1. Understand | what the film is for, who sees it, what the references really do | below |
| 2. Story and staging | a beat list; who stands where and why | `references/story-and-staging.md` |
| 3. Set up | cinekit on a development server, OBS ready, the example played | `references/setup.md` |
| 4. Write the film | `films/<name>.lua` | `references/shot-api.md`, `references/camera.md`, `references/vehicles.md` |
| 5. Rehearse, then film | takes, and lists of where every shot lies | below |
| 6. Cut, sound, words | `film.mp4` | `references/edit-and-sound.md` |
| 7. Look at every shot, large | corrections, then the film | below |

When something goes wrong, look into `references/pitfalls.md` first: it lists symptoms with their causes, and most of them cost hours to find.

## 1. Understand before planning

Ask, or find out from what you already have: what is shown (script, map, vehicle, server), where it will be published, how long, which language, music or not, narration or not, what must be seen of the product.

If there are reference videos, **watch them large, shot by shot**. Thumbnails and averages mislead: a film that measured as "calm" turned out to be 45 cuts a minute with fifty people in it. For each reference write down story, number of people, lenses, kinds of cameras, light, lettering, cuts per minute. Take the level, never the shots: do not rebuild somebody else's film.

What good showcase films have in common:

- **Something happens first**, the product comes later. The first two seconds are the hook.
- **A cut every 1 to 2 beats**, hard, on the beat. Hardly any transitions.
- **Cameras that belong to the world**: security camera, drone, phone, side of a car.
- **Wide lenses (55 to 75 degrees), low, tilted a little, something close to the lens.** Never the product alone in the middle.
- **People who do something**, for a reason.
- **Strong light and colour**, readable at night.
- **The product for real**: its own animations and its own screen, large.

## 2. Story and staging

Write the story in one sentence, then a beat list. Then, **before any shot**, write the cast: who each person is, where they stand, why they are there, how they react, and keep them on those marks from shot to shot. People and things that are only there to fill the picture are noticed at once and read as "random". Read `references/story-and-staging.md`.

Show the user the story and two or three still looks before filming everything. A minute of agreement saves an hour of filming.

## 5. Rehearse, then film

Film in this order; every skipped rehearsal comes back as a second take.

1. **Rehearse at normal speed**, a few shots at a time:
   `python scripts/film.py --resource <resources>/cinekit --film <name> --shots a,b,c --slow 1 --recordings <folder> --take r.shots.json`
2. Look at the pictures. Fix framing, timing, light, people. Rehearse only what was changed.
3. **Film** without `--slow`: every shot runs at its own slow motion (4 by default; 8 for fast moves, 12 for a car that passes the lens). The recorded pictures become real motion blur in the cut.
4. `find_shots.py` runs by itself and tells whether every shot has the pictures it should have. If not, the recording is uneven: see pitfalls.

The game may stay in the background meanwhile. Never film on a public server.

## 6. Cut, sound, words

`scripts/cut.py` takes `edit.json` (start from `assets/edit.example.json`): places in beats, a look for every shot, overlays, sound. `--draft` is quick. Sound from `scripts/mix.py`, narration from `scripts/voice/speak.mjs`, moving graphics from `scripts/overlays.mjs`. Read `references/edit-and-sound.md`.

If the user asked for narration or music, put it on the list at the beginning and tick it off here. It is easy to finish the picture and forget the voice.

## 7. Look at every shot, large

`python scripts/check.py film.mp4 edit.json sheets` finds black and frozen pictures, missing cuts and uneven moves by numbers, and writes contact sheets with three large pictures of every shot.

**Open every sheet and look at it.** Numbers do not see a bag that floats in the air, a stranger in the background, a machine that says "out of service", a fire left over from the scene before, or a car upside down. All of these have happened, and all of them passed the numbers. For each shot ask: does everybody have a reason to be there? Does anything float, sink, or stand still that should move? Is the eye led to the right place? Can the words be read?

You cannot hear. Say so, tell the user the measured levels, and ask them to listen.

## Being a good guest

The film is made on somebody's server, with somebody's character and computer.

- **Development server only.** `cinekit_files` lets a file start films: never switch it on on a public server.
- The kit makes the player invisible, frozen and invincible, and puts them back afterwards. If filming is interrupted, check that the character is alive, visible and in a safe place, not in the middle of a road.
- Before changing the resource that is being filmed (a hook to trigger its animations, a test mode), keep the original, and compare afterwards.
- Everything in the kit is local to the player who films. Explosions are the exception: the server may pass them on.
- Take cinekit out, or at least switch `cinekit_files` off, when the film is done.
- Say before publishing: commercial music may be claimed or blocked. `mix.py` also writes a version without music.

## Files

- `assets/cinekit/`: the FiveM resource. Copy it into the server's resources. `films/example.lua` is a complete film of six seconds that shows every idea; start from it.
- `assets/*.example.json`: cut, overlays, sound and narration of that example.
- `assets/overlays/overlay.html`: the moving graphics; add your own kinds there.
- `scripts/`: `film.py`, `find_shots.py`, `cut.py`, `mix.py`, `sounds.py`, `overlays.mjs`, `check.py`, `voice/speak.mjs`. Each explains itself at the top.
