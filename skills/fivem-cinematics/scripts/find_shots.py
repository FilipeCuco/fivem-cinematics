"""Finds every shot of a recording between the blacks and names it.

  python find_shots.py recording.mp4 cinekit/out/last.json take_a.shots.json

Reads the brightness of every picture, and the times cinekit wrote down. Both have to agree, so a dark shot is found too and a game that was
seen before or after the film is not mistaken for one. Prints how many pictures every shot has against how many it should have:
if they differ, the recording is uneven (see references/pitfalls.md).
"""
import os, sys
from cinelib import grey, load, probe, save


def runs(light, dark=2.0, least=12):
    out, a = [], None
    for i, v in enumerate([*light, 0.0]):
        if v > dark and a is None:
            a = i
        elif v <= dark and a is not None:
            if i - a >= least:
                out.append((a, i - a))
            a = None
    return out


def match(found, shots, fps):
    """the shift in time at which most shots of the list lie on a bright stretch of the recording"""
    want = [(s['start'] * fps / 1000, s['ms'] * fps / 1000) for s in shots]
    best = (-1, 0.0)
    for f, n in found:
        for w, m in want:
            if abs(n - m) > max(4, m * .04):
                continue
            off = f - w
            hits = sum(any(abs(g - (a + off)) < 9 and abs(k - b) < max(5, b * .05) for g, k in found) for a, b in want)
            if hits > best[0]:
                best = (hits, off)
    return best


def main(video, log, out):
    info = load(log)
    info = info.get('result', info)
    w, h, fps, sec = probe(video)
    light = [sum(b) / len(b) for b in grey(video, 32, 16, 'crop=iw:ih*0.84:0:ih*0.16,')]  # the top holds the marks of FiveM
    found, shots = runs(light), info['shots']
    if not shots:
        sys.exit('nothing was filmed: ' + '; '.join(info.get('notes', [])))
    hits, off = match(found, shots, fps)
    if hits <= 0:
        sys.exit('no shot of the list was found in this recording. All black? Then OBS did not catch the game. Another film? Then the list belongs to another recording.')
    res, bad = {}, 0
    for s in shots:
        a, n = s['start'] * fps / 1000 + off, s['ms'] * fps / 1000
        near = [r for r in found if abs(r[0] - a) < 14 and abs(r[1] - n) < max(8, n * .06)]
        first, count = near[0] if near else (round(a) + 1, int(n) - 2)
        should = round(s['len'] * s['slow'] * fps)
        ok = bool(near) and abs(count - should) <= max(3, should * .015)
        bad += not ok
        res[s['name']] = {'first': first, 'count': count, 'slow': s['slow'], 'seconds': s['len']}
        print(f"{s['name']:14s} from {first:6d}, {count:4d} pictures, should be {should:4d}{'' if ok else '   <-- ' + ('uneven' if near else 'taken from the times, too dark to see')}")
    save(out, {'video': os.path.abspath(video), 'fps': fps, 'size': [w, h], 'shots': res})
    for n in info.get('notes', []):
        print('note of the game:', n)
    print(f'{len(res)} shots, {bad} to look at -> {out}')
    return bad


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
