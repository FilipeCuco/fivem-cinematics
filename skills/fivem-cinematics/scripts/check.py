"""Looks at every picture of the finished film: python check.py film.mp4 edit.json sheets_folder

Prints black and frozen pictures, cuts that are not there, and how even every shot moves. Writes contact sheets, three large pictures for every shot.
LOOK at the sheets, one by one. Numbers do not see a bag that floats in the air or somebody who stands in the wrong place.
"""
import os, sys
from cinelib import grey, load, probe, run
from cut import frames


def main(film, edit, folder):
    E = load(edit)
    E.setdefault('fps', 60)
    cuts = [(c['shot'], *frames(c, E)) for c in E['cuts']]
    P = list(grey(film, 96, 54))
    diff = [0.0] + [sum(abs(x - y) for x, y in zip(P[i], P[i - 1])) / len(P[0]) for i in range(1, len(P))]
    light = [sum(p) / len(p) for p in P]
    end, bad = cuts[-1][1] + cuts[-1][2], 0
    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(('ok    ' if ok else 'LOOK  ') + text)
    say(len(P) == end, f'{len(P)} pictures, {end} wanted')
    black, frozen = [i for i, v in enumerate(light) if v < 3], [i for i in range(1, len(P)) if diff[i] < .02]
    say(not black, f'black pictures: {black[:12] or "none"}')
    say(not frozen, f'frozen pictures: {frozen[:12] or "none"}')
    for name, f, n in cuts:
        inside = diff[f + 1:f + n]
        if not inside:
            continue
        mean = sum(inside) / len(inside)
        jumps = [abs(b - a) / (a + b + .3) for a, b in zip(inside, inside[1:])]
        uneven = sum(jumps) / max(1, len(jumps))
        hard = max(inside)
        note = []
        if f and diff[f] < mean * 1.5 and diff[f] < 6: note.append('the cut is hardly seen')
        if uneven > .22: note.append('moves unevenly')
        if hard > 40 and hard > mean * 8: note.append(f'a jump inside it at picture {f + 1 + inside.index(hard)}')
        say(not note, f'{name:14s} light {sum(light[f:f + n]) / n:4.0f}  moves {mean:5.2f}  uneven {uneven:.3f}  {"; ".join(note)}')
    os.makedirs(folder, exist_ok=True)
    pick = [f + round(n * q) for _, f, n in cuts for q in (.08, .5, .92)]
    rows = 5
    for s in range(0, len(cuts), rows):
        some = pick[s * 3:(s + rows) * 3]
        out = os.path.join(folder, f'sheet_{s // rows + 1:02d}.jpg')
        run(['-i', film, '-vf', f"select='{'+'.join(f'eq(n,{p})' for p in some)}',scale=760:-2,tile=3x{-(-len(some) // 3)}:padding=4", '-frames:v', 1, '-fps_mode', 'passthrough', '-q:v', 3, out], 'contact sheet')
        print(out, ' '.join(c[0] for c in cuts[s:s + rows]))
    print('nothing found by numbers; now look at the sheets' if not bad else f'{bad} things to look at')
    return bad


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sys.exit(1 if main(*sys.argv[1:]) else 0)
