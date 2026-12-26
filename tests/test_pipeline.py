"""The whole way without the game: a made-up recording with black between its shots goes through find_shots, cut and check.
   python tests/test_pipeline.py        needs ffmpeg; numpy for the sound part (left out without it)"""
import json, os, subprocess, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'fivem-cinematics')
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
import check, cinelib, cut, find_shots

passed = 0


def ok(what, text):
    global passed
    if not what:
        sys.exit('FAILED: ' + text)
    passed += 1


def fails(fn, *a):
    try:
        fn(*a)
    except SystemExit as e:
        return e.code not in (None, 0) and str(e.code)
    return False


def recording(path, shots, lead=1.0):
    """what OBS would see: the game, black, and every shot as a bright moving picture that is `slow` times longer. Returns the list cinekit writes"""
    parts, log, t, black = [], [], 0.0, 0.7
    parts.append(f'testsrc2=s=640x360:r=60:d={lead},eq=brightness=0.1')  # the game before the film
    t = black
    parts.append(f'color=black:s=640x360:r=60:d={black}')
    for i, (name, sec, slow) in enumerate(shots):
        d = round(sec * slow * 60) / 60
        parts.append(f"testsrc2=s=640x360:r=60:d={d},hue=h={i * 70},scroll=h=0.002")
        log.append({'name': name, 'len': sec, 'slow': slow, 'start': round(t * 1000), 'ms': round(d * 1000)})
        t += d
        parts.append(f'color=black:s=640x360:r=60:d={black}')
        t += black
    graph = ';'.join(f'{p},setsar=1,format=yuv420p[p{i}]' for i, p in enumerate(parts)) + ';' + ''.join(f'[p{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1[v]'
    cinelib.run(['-filter_complex', graph, '-map', '[v]', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 12, '-r', 60, path], 'the made-up recording')
    return {'id': 'x', 'result': {'film': 'x', 'fps': 60, 'shots': log, 'notes': []}}


def main():
    d = tempfile.mkdtemp(prefix='cinekit_test_')
    p = lambda *a: os.path.join(d, *a)
    shots = [('one', 1.22, 4), ('two', 0.72, 8), ('three', 1.22, 1), ('heat', 0.72, 4), ('heat_warm', 0.72, 4)]
    cinelib.save(p('last.json'), recording(p('rec.mp4'), shots))

    bad = find_shots.main(p('rec.mp4'), p('last.json'), p('a.shots.json'))
    a = cinelib.load(p('a.shots.json'))
    ok(bad == 0, 'every shot is found')
    want = 60 + 42
    for name, sec, slow in shots:
        s, n = a['shots'][name], round(sec * slow * 60)
        ok(abs(s['first'] - want) <= 1, f"{name} begins at {s['first']}, wanted {want}")
        ok(abs(s['count'] - n) <= 1, f"{name} has {s['count']} pictures, wanted {n}")
        want += n + 42
    other = {'result': {'shots': [{'name': 'z', 'len': 5, 'slow': 9, 'start': 0, 'ms': 44000}], 'notes': []}}
    cinelib.save(p('other.json'), other)
    ok(fails(find_shots.main, p('rec.mp4'), p('other.json'), p('n.json')), 'the list of another film is refused')

    os.makedirs(p('ov'))
    cinelib.run(['-f', 'lavfi', '-i', 'color=red@0.8:s=1920x1080:r=60:d=0.2,format=rgba', '-start_number', 0, p('ov', '%04d.png')], 'overlay')
    with wave.open(p('mix.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\0\0\0\0' * 48000 * 3)
    E = {'fps': 60, 'bpm': 120, 'size': [640, 360], 'crop': 1.08, 'takes': {'A': 'a.shots.json'}, 'sound': 'mix.wav',
         'cuts': [{'shot': 'one', 'take': 'A', 'beats': [0, 2], 'skip': 3, 'look': 'night', 'bright': 1.2}, {'shot': 'two', 'take': 'A', 'beats': [2, 3], 'skip': 4, 'look': 'day'},
                  {'shot': 'three', 'take': 'A', 'beats': [3, 5], 'look': 'cctv'}, {'shot': 'heat', 'warm': 'heat_warm', 'take': 'A', 'beats': [5, 6], 'look': 'heat'}],
         'overlays': [{'frames': 'ov/%04d.png', 'count': 12, 'beats': [2, 3], 'fade': 6}]}
    cinelib.save(p('edit.json'), E)
    cut.main(p('edit.json'), p('film.mp4'))
    w, h, fps, sec = cinelib.probe(p('film.mp4'))
    ok((w, h, round(fps)) == (640, 360, 60), f'size and rate: {w} {h} {fps}')
    ok(abs(sec - 3.0) < .06, f'length {sec}')
    P = list(cinelib.grey(p('film.mp4'), 32, 18))
    ok(len(P) == 180, f'{len(P)} pictures, wanted 180')
    stamp = [os.path.getmtime(os.path.join(d, '.cut', f)) for f in os.listdir(p('.cut')) if f.endswith('.mp4')]
    E['cuts'][1]['bright'] = 1.3
    cinelib.save(p('edit.json'), E)
    cut.main(p('edit.json'), p('film.mp4'))
    now = [os.path.getmtime(os.path.join(d, '.cut', f)) for f in os.listdir(p('.cut')) if f.endswith('.mp4')]
    ok(len(now) == len(stamp) + 1, 'only the changed shot is rendered again')
    ok(check.main(p('film.mp4'), p('edit.json'), p('sheets')) == 0, 'the check finds nothing in a good film')
    ok(len(os.listdir(p('sheets'))) == 1, 'a sheet is written')

    E['cuts'][0]['skip'] = 60
    cinelib.save(p('edit.json'), E)
    ok('left out in front' in (fails(cut.main, p('edit.json'), p('n.mp4')) or ''), 'a shot that is too short is refused with a reason')
    E['cuts'][0]['skip'] = 3
    E['cuts'][1]['beats'] = [2.5, 3]
    cinelib.save(p('edit.json'), E)
    ok('ends at' in (fails(cut.main, p('edit.json'), p('n.mp4')) or ''), 'a hole in the film is refused')

    # a film with a frozen and a black stretch has to be noticed
    cinelib.run(['-f', 'lavfi', '-i', 'testsrc2=s=640x360:r=60:d=1', '-f', 'lavfi', '-i', 'color=black:s=640x360:r=60:d=1', '-f', 'lavfi', '-i', 'color=gray:s=640x360:r=60:d=1',
                 '-filter_complex', '[0][1][2]concat=n=3:v=1', '-r', 60, p('bad.mp4')], 'bad film')
    E['cuts'][1]['beats'] = [2, 3]
    cinelib.save(p('edit.json'), E)
    ok(check.main(p('bad.mp4'), p('edit.json'), p('sheets2')) > 0, 'black and frozen pictures are found')

    try:
        import numpy as np, mix, sounds
    except ImportError:
        print('numpy is missing: the sound is not tested')
    else:
        for n, f in sounds.SOUNDS.items():
            x = f()
            ok(np.isfinite(x).all() and .3 < np.abs(x).max() < 1.6, f'sound {n}')
        os.makedirs(p('voice'))
        t = np.arange(48000) / 48000
        for i in ('v01', 'v02'):
            sounds.write(p('voice', i + '.wav'), .4 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 3 * t) > -.5))
        sounds.write(p('song.wav'), .5 * np.sin(2 * np.pi * 110 * np.arange(48000 * 8) / 48000))
        cinelib.save(p('narration.json'), {'lines': [{'id': 'v01', 'beat': .5, 'say': 'a'}, {'id': 'v02', 'beat': 3.5, 'say': 'b'}]})
        Q = {'bpm': 120, 'beats': 6, 'music': {'file': 'song.wav', 'from': 1, 'curve': [[0, 0], [1, 1], [6, 1]]}, 'voice': {'lines': 'narration.json', 'folder': 'voice'},
             'sounds': [{'name': 'hit', 'beat': 0, 'gain': .5}, {'name': 'blast', 'beat': 3, 'gain': .5, 'pan': .2}, {'file': 'voice/v01.wav', 'beat': 5.5}]}
        cinelib.save(p('sound.json'), Q)
        mix.main(p('sound.json'), p('mix.wav'))
        for n in ('mix.wav', 'mix_no_music.wav', 'mix_no_voice.wav'):
            with wave.open(p(n)) as q:
                ok(q.getnframes() == 144000 and q.getframerate() == 48000, n)
        cinelib.save(p('narration.json'), {'lines': [{'id': 'v01', 'beat': 0, 'say': 'a'}, {'id': 'v02', 'beat': 1, 'say': 'b'}]})
        ok('before the line before' in (fails(mix.main, p('sound.json'), p('n.wav')) or ''), 'two lines at once are refused')

    # the examples fit together
    A = os.path.join(SKILL, 'assets')
    ex, so, na = (cinelib.load(os.path.join(A, f'{n}.example.json')) for n in ('edit', 'sound', 'narration'))
    ends = [c['beats'] for c in ex['cuts']]
    ok(all(a[1] == b[0] for a, b in zip(ends, ends[1:])) and ends[-1][1] == so['beats'], 'the example cut has no hole and is as long as its sound')
    ok(ex['bpm'] == so['bpm'] == na['bpm'], 'one tempo in all examples')
    with open(os.path.join(A, 'cinekit', 'films', 'example.lua'), encoding='utf-8') as f:
        lua = f.read()
    ok(all(f"'{c['shot']}'" in lua for c in ex['cuts']), 'every shot of the example cut exists in films/example.lua')
    print(f'\nall {passed} checks passed')


if __name__ == '__main__':
    main()
