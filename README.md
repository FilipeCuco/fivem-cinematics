# fivem-cinematics

A skill for Claude that makes professional cinematics inside FiveM / GTA V: from "I need a trailer for my script" to a finished mp4. It brings its own film resource for the game, and everything around it: filming, cutting, sound, narration, graphics, checking.

![The example film](docs/media/example.gif)

*The example that comes with it: 6 seconds, 5 shots, filmed and cut by the scripts in this repository. [With sound](docs/media/example.mp4).*

![Looks: drone with heat vision, live stream on a phone, security camera, end card](docs/media/looks.jpg)

## What it does

- **Thinks before it films.** Story, beat list, a cast in which everybody has a reason to be there. That is the part that makes a film good, and most of the skill is about it.
- **Films written as code.** A film is one Lua file. Change it, play it, no restart.
- **Vehicles that really drive.** The physics of the game moves them: wheels roll, springs work, nothing sinks into the road.
- **Real motion blur.** Shots are filmed 4 to 12 times slower and averaged.
- **Cameras of the world.** Security camera, drone with heat vision, live stream, side of the car, names that stand in the street.
- **Cut on the beat** with FFmpeg; only what has changed is rendered again.
- **Sound without samples**: engines, tyres, blasts, sirens, clicks, made in code; music and narration mixed with ducking, plus versions without music and without voice.
- **Checks every picture**, and tells Claude to look at every shot large, because numbers do not see a bag that floats in the air.

You can also use the tools by hand, without Claude.

## Install

**As a plugin of Claude Code**

```
/plugin marketplace add <owner>/fivem-cinematics
/plugin install fivem-cinematics@fivem-cinematics
```

**By hand**: copy `skills/fivem-cinematics` to `~/.claude/skills/fivem-cinematics` (Windows: `%USERPROFILE%\.claude\skills\fivem-cinematics`), or to `.claude/skills/` of one project.

Then ask for what you need:

> Make a 40 second trailer for my car dealership script. Dark, fast, with a female voice in English.

> The wheels of the cars in my cinematic don't turn and they sink into the road. Can you fix that?

## What you need

| | For |
| --- | --- |
| FiveM and a **development** server you control | filming |
| [OBS Studio](https://obsproject.com) | recording |
| [FFmpeg](https://ffmpeg.org/download.html) | cutting, checking |
| Python 3.10+, `numpy` | cutting, sound |
| Node 22+ and Chrome, Edge, Brave or Chromium | labels, end cards, overlays |
| Node 22+ and a one-time download of the [Kokoro](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX) voice | narration (optional) |

Setting up takes about a quarter of an hour: [setup.md](skills/fivem-cinematics/references/setup.md).

## By hand, in short

```
# server.cfg of the development server
set cinekit_files true
add_ace group.admin command.cine allow
ensure cinekit
```

```
python scripts/film.py --resource <resources>/cinekit --film example --recordings <obs folder> --obs <obs64.exe> --profile Cine --collection Cine --take take_a.shots.json
node   scripts/overlays.mjs overlays.json ov
python scripts/mix.py sound.json mix.wav
python scripts/cut.py edit.json film.mp4
python scripts/check.py film.mp4 edit.json sheets
```

## Documentation

| | |
| --- | --- |
| [SKILL.md](skills/fivem-cinematics/SKILL.md) | the seven steps |
| [Story and staging](skills/fivem-cinematics/references/story-and-staging.md) | beats, cast, marks, phases |
| [Camera and light](skills/fivem-cinematics/references/camera.md) | positions, lenses, movement, lamps |
| [Vehicles](skills/fivem-cinematics/references/vehicles.md) | ways, slides, why wheels stand still |
| [Shot API](skills/fivem-cinematics/references/shot-api.md) | every field of a film, every function of the kit |
| [Cut, sound, words](skills/fivem-cinematics/references/edit-and-sound.md) | cutting, overlays, mixing, narration |
| [Pitfalls](skills/fivem-cinematics/references/pitfalls.md) | symptom, cause, cure |
| [example.lua](skills/fivem-cinematics/assets/cinekit/films/example.lua) | a complete film, with comments |

## Safety

- `cinekit_files` lets a file on the server start films. It is off by default and belongs on a development server only.
- Films are Lua code and run in the game of whoever plays them. Read a film from somebody else before you play it, like any resource.
- `/cine` needs the permission `command.cine`. The server only sends files from `films/`, never a path.
- `film.py` only ends the OBS that it has started itself.

## What has been tried

Tried in the game and on the computer: the example from filming to the finished film, single shots filmed again, heat vision, phone, security camera, blast, end card, mistakes in a film, all scripts of the cut, the sound and the check, and the narration with a model that was already there.

**Not tried yet**: `film.py --manual`, `/cine stop`, the first download of the voice by `npm install`, the test cases in `skills/fivem-cinematics/evals`, anything but Windows 11. Tell us how it went.

## Contributing

New looks, sounds, overlay kinds, film files and above all new lines for the pitfalls are very welcome: [CONTRIBUTING.md](CONTRIBUTING.md).

Wanted most: control of OBS over its websocket instead of ending it, a take recorder for real players and fights, linear-light motion blur, more languages for the narration, Linux paths for the tools around the game.

## License

[MIT](LICENSE), NORTHSTAR and contributors. Use it for paid work too.

Not affiliated with Rockstar Games, Take-Two Interactive, Cfx.re or Anthropic. Grand Theft Auto V and everything seen in the pictures of the game belong to their owners. Music is not included; make sure you may use the song you choose.
