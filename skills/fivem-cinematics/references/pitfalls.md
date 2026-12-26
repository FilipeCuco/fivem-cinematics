# Pitfalls: symptom, cause, cure

Every line was met while making real films. Add yours (see CONTRIBUTING.md).

## The picture stutters or looks robotic

| Symptom | Cause | Cure |
| --- | --- | --- |
| a small steady stumble in every camera move | the game draws 70 to 190 pictures a second, the recorder takes 60: some moments twice, others never. Measured: 0.52 px of unevenness, 0.09 px afterwards | `client/pace.js` holds the game at 60 while filming (cinekit does it); Game Capture, not Window Capture |
| `find_shots` says "uneven" | the computer does not reach 60 pictures a second | lower the graphics settings; the slow motion makes up for it |
| single copies in the blur | too fast for its slow motion | `slow = 12` |
| the first picture of a shot is dark | the blur reaches back into the black | `skip` at least 1 |
| moves feel mechanical | every shot starts and stops, or every shot brakes | camera moves already at the cut; vary |

## People and things

| Symptom | Cause | Cure |
| --- | --- | --- |
| a bag or phone floats in the air | the thing was held by somebody who was put on a new mark or deleted | `k.hold` ties it to the person. With natives of your own: delete the thing first |
| somebody stands in the picture who does not belong there | driver of a car that was deleted, person of an earlier shot, passer-by | the kit sweeps before every shot; use `k.clear()` between scenes |
| people jump up or crouch when something explodes | the game makes them react, also when they are told not to | `k.blast` puts them back into their clip; `calm = false` if they should react |
| a fire or smoke from the scene before | effects outlive their shot | `k.nofx()` at the beginning of every phase |
| black figures cannot be seen | dark on dark | lamp near faces, `bright` up to 1.9 |
| one colour swallows everything | coloured lamps too strong | `power` below 2, add neutral light |

## Vehicles

See vehicles.md: wheels that stand still, sinking wheels, cars that fly or flip.

## The set

| Symptom | Cause | Cure |
| --- | --- | --- |
| all shots are black or show the underside of the map | the player fell through ground that was not loaded, and the set unloaded with them | frozen player, solid spot, `film.player` nearer |
| the game camera is seen instead of the film | another resource switched scripted cameras off (spawn, death screen) | the kit switches its own on again in every picture |
| ground missing, grey plane | the place is not loaded yet | `k.wait(4)` in `set` after a change of place |
| the light jumps in the middle of a shot | the weather was still changing | wait 5 to 7 s after `k.day` with another weather |
| an awning, pole or hydrant in the picture | not seen in the plan | look at begin, middle and end of every shot in the rehearsal |
| a machine or shop is "closed" or half open | the script was still busy with the action before | wait for its state, not for a time |

## Recording

| Symptom | Cause | Cure |
| --- | --- | --- |
| recording completely black | OBS did not catch the game. It needs about 12 s after OBS was closed before the game can be caught again | `film.py` waits for the log of OBS and tries again; better one long recording than many short ones |
| OBS waits in a dialog at the start | the mark of an unclean end in `%APPDATA%/obs-studio/.sentinel` | `film.py` removes the one it caused. Do not delete others: they may belong to a running OBS |
| the last shot is missing | OBS was ended while the encoder still held pictures | wait 3 s (built in) |
| the recording is silent | the game is silent while its window is in the background | make the sound in code |

## The game around the film

| Symptom | Cause | Cure |
| --- | --- | --- |
| the character is dead afterwards | a real explosion (damage) near the unseen player, or left standing in a road | damage 0, player away and invincible, put back to a safe place |
| death screen over the recording | as above | revive with the command of the server, film again |
| other players see things | explosions are passed on by the server | film alone on a development server |

## Working method

- **A check is only as good as its size.** Small contact sheets hid a floating bag through three rounds. Look at three large pictures of every shot.
- **Do not replace looking by measuring**: an average said "calm" about a film with fifty people and a cut every 0.8 s.
- A signal that says "done" may be from the run before. Give every run its own number (cinekit does).
- Fix causes in the phase function, not in one shot, or the next take has the fault again.
- After a retake compare continuity with the shots before and after it.
