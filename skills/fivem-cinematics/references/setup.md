# Setting up

Once per computer, about a quarter of an hour. Ask before installing or downloading anything for the user.

## 1. cinekit on a development server

Copy `assets/cinekit` into the `resources` folder of the server, then in `server.cfg`:

```
set cinekit_files true            # only on a development server: lets scripts/film.py start films
add_ace group.admin command.cine allow
ensure cinekit
```

In the game: `/cine example all 1` plays the example at normal speed. If nothing happens, the player lacks the permission `command.cine`.

Without `cinekit_files` everything works by hand: `/cine <film>` and a recording started by you (`film.py --manual`).

## 2. OBS

1. A profile of its own (Profile, New), for example `Cine`: 1920 x 1080, **60 pictures a second**, recording format **Hybrid MP4** or **MKV**, encoder of the graphics card, quality "indistinguishable" or 40 Mbit/s and more.
2. A scene collection of its own, `Cine`, with one source: **Game Capture**, mode "Capture specific window", the window of FiveM, cursor off. *Not* Window Capture: it runs with the refresh of the monitor and repeats pictures.
3. FiveM in a borderless window of 1920 x 1080, not minimized. It may lie behind other windows.

`film.py` starts OBS, waits until its log says that the game was caught, films, and ends OBS hard. That is why the format must survive an unclean end: a normal MP4 would be lost.

```
python scripts/film.py --resource D:/server/resources/cinekit --film example --recordings D:/Videos ^
       --obs "C:/Program Files/obs-studio/bin/64bit/obs64.exe" --profile Cine --collection Cine --take take_a.shots.json
```

## 3. FFmpeg, Python, Node

- FFmpeg with libx264 in the PATH, or `FFMPEG_DIR` set to its folder.
- Python 3.10 or newer. Only `mix.py` and `sounds.py` need numpy.
- Node 22 or newer and Chrome, Edge, Brave or Chromium for overlays; Node also for the narration.

## 4. The proof

Film the example, then in a new folder with the example files from `assets/` (names without `.example`):

```
node   scripts/overlays.mjs overlays.json ov
python scripts/mix.py sound.json mix.wav
python scripts/cut.py edit.json film.mp4
python scripts/check.py film.mp4 edit.json sheets
```

Six seconds of film that look like the example in the README mean that everything is right.
