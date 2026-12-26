"""Music, voice and sounds in one track: python mix.py sound.json mix.wav        (needs numpy)

Also writes mix_no_music.wav and mix_no_voice.wav: a film with commercial music cannot be published everywhere, and with these another song is quickly in.

sound.json (see assets/sound.example.json)
  bpm, beats               the length of the film, as in edit.json
  music                    { file, from_beat | from, first, gain, curve: [[beat, gain], ...] }
                           first = second of the song at which its beat 0 lies; from_beat = the beat of the song that is heard at the beginning of the film
  voice                    { lines: "narration.json", folder: "voice" }     every line has id, beat, say; the wavs are <folder>/<id>.wav (scripts/voice)
  sounds                   [{ name, beat, gain, pan, and the arguments of the sound in sounds.py }, or { file, beat, gain, pan }]
"""
import json, os, subprocess, sys
import numpy as np
import sounds
from cinelib import load, tool

R = sounds.R


def read(path):
    r = subprocess.run([tool('ffmpeg'), '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(R), '-'], capture_output=True)
    if r.returncode:
        sys.exit(f'cannot read {path}: {r.stderr.decode(errors="replace")[-400:]}')
    return np.frombuffer(r.stdout, '<f4').reshape(-1, 2).copy()


def tone(x, low=0, high=1e9, shelf=None):
    f = np.fft.rfftfreq(len(x), 1 / R)
    h = 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
    if shelf:
        h = h * (1 + (10 ** (shelf[1] / 20) - 1) / (1 + (shelf[0] / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(np.fft.rfft(x) * h, len(x)).astype(np.float32)


def speak(path):
    """one line: clear, even, always as loud as the others"""
    x = tone(read(path).mean(1), 80, 1e9, (5200, 2.5))
    level = np.sqrt(np.convolve(x ** 2, np.ones(1440) / 1440, 'same')) + 1e-6
    x = x * np.convolve(np.minimum(1, (level / .063) ** (-2 / 3)), np.ones(960) / 960, 'same')
    return x * .17 / np.sqrt((x[np.abs(x) > .01] ** 2).mean())


def main(path, out):
    S, here = load(path), os.path.dirname(os.path.abspath(path))
    at = lambda p: p if os.path.isabs(p) else os.path.join(here, p)
    beat = 60 / S['bpm']
    N = round(S['beats'] * beat * R)
    t = np.arange(N) / R
    music, fx, voice, says = (np.zeros((N, 2), np.float32) for _ in range(4))
    m = S.get('music')
    if m:
        song = read(at(m['file']))
        a = int((m.get('first', 0) + m['from_beat'] * beat if 'from_beat' in m else m.get('from', 0)) * R)
        x = song[a:a + N]
        if len(x) < N:
            print(f'the song ends {(N - len(x)) / R:.1f} s before the film')
        curve = m.get('curve') or [[0, 1], [S['beats'], 1]]
        music[:len(x)] = x
        music *= (m.get('gain', .8) * np.interp(t / beat, *zip(*curve)))[:, None]
        song_level = np.sqrt((x ** 2).mean())
        music *= .13 / max(song_level, 1e-6)
    for s in S.get('sounds', []):
        s = dict(s)
        b, gain, side = s.pop('beat'), s.pop('gain', .3), s.pop('pan', 0)
        if 'file' in s:
            x = read(at(s['file']))
        else:
            name = s.pop('name')
            if name not in sounds.SOUNDS:
                sys.exit(f'there is no sound {name}; there are {", ".join(sounds.SOUNDS)}')
            x = sounds.SOUNDS[name](**s)
        x = sounds.pan(x, side) if x.ndim == 1 else x
        i = int(b * beat * R)
        x = x[max(0, -i):]
        i = max(0, i)
        n = min(len(x), N - i)
        if n > 0:
            fx[i:i + n] += (x[:n] * gain).astype(np.float32)
    v, lines = S.get('voice'), []
    if v:
        lines = load(at(v['lines']))['lines']
        last = 0
        for l in lines:
            x = speak(os.path.join(at(v['folder']), l['id'] + '.wav'))
            a = int(l['beat'] * beat * R)
            if a < last:
                sys.exit(f"{l['id']} begins {(last - a) / R:.2f} s before the line before it has ended")
            if a + len(x) > N:
                sys.exit(f"{l['id']} ends {(a + len(x) - N) / R:.2f} s after the film")
            voice[a:a + len(x)] += x[:, None]
            says[a:a + len(x)] = 1
            last = a + len(x)
        room = sounds.rng.standard_normal((int(.5 * R), 2)) * np.exp(-np.arange(int(.5 * R)) / R / .09)[:, None]  # a dry voice stands beside the picture
        room[:600] = 0
        room = np.stack([tone(room[:, c], 250, 6000) for c in (0, 1)], 1)
        room /= np.sqrt((room ** 2).sum(0))
        L = N + len(room)
        voice += .075 * np.stack([np.fft.irfft(np.fft.rfft(voice[:, c], L) * np.fft.rfft(room[:, c], L), L)[:N] for c in (0, 1)], 1).astype(np.float32)
        k = int(.16 * R)
        w = np.hanning(2 * k + 1)
        says = np.convolve(np.pad(says[:, 0], k, 'edge'), w / w.sum(), 'same')[k:-k][:, None]
    under = music * (1 - .72 * says) + fx * (1 - .66 * says)
    base, ext = os.path.splitext(out)
    def finish(name, x, level):
        if not np.abs(x).max():
            return
        x = np.tanh(x * 10 ** (level / 20) / np.sqrt((x ** 2).mean()) / .95) * .95
        x[-960:] *= np.linspace(1, 0, 960)[:, None]
        sounds.write(name, x)
        print(f'{name}: {N / R:.2f} s, peak {np.abs(x).max():.2f}')
    finish(out, voice + under, -14)
    finish(base + '_no_music' + ext, voice + fx * (1 - .5 * says), -18)
    finish(base + '_no_voice' + ext, music + fx, -14)
    db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)
    for l in lines:
        a = int(l['beat'] * beat * R)
        p, q = (np.stack([tone(z[a:a + int(1.2 * R), c].copy(), 300, 4000) for c in (0, 1)], 1) for z in (voice, under))
        d = db(p) - db(q)
        print(f"{l['id']}: the voice is {d:.1f} dB above the rest{'' if d > 4 else '   <-- hard to understand; put it where less happens or lower the sounds there'}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
