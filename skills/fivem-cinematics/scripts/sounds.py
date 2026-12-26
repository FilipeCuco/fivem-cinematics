"""Sounds made in code (needs numpy). The game is silent while its window is in the background, and slow motion makes its sound useless anyway.

Every function gives an array at 48 kHz, about 1 loud, mono or [n, 2]. `seconds` is always the length; the other arguments are explained in each one.
python sounds.py folder    writes every sound with its usual settings as a wav, for listening.
Add your own: write a function, put @sound above it. Its name is the name in sound.json.
"""
import sys, wave
import numpy as np

R = 48000
SOUNDS = {}
rng = np.random.default_rng(11)


def sound(f):
    SOUNDS[f.__name__] = f
    return f


def sec(d): return np.arange(int(d * R)) / R
def env(u, *p): return np.interp(u, *zip(*p))
def loud(y): return y / max(1e-9, np.abs(y).max())


def noise(n, lo, hi):
    """noise between two pitches"""
    f = np.fft.rfftfreq(n, 1 / R)
    s = np.fft.rfft(rng.standard_normal(n)) / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    return loud(np.fft.irfft(s, n))


def motor(u, turns, load=1.0):
    f = np.interp(u, *zip(*turns))
    p = 2 * np.pi * np.cumsum(f) / R
    y = sum(np.sin(p * k + k) / k ** .9 * (1 + .25 * np.sin(p * k * .5)) for k in (.5, 1, 1.5, 2, 3, 4, 5, 6))
    return loud(np.tanh(y * 1.3 * load) + .25 * noise(len(u), 200, 2500) * (.6 + .4 * np.sin(p)))


def pan(y, k):
    """k from -1 (left) to 1 (right), a number or one for every sample"""
    k = np.clip(k, -1, 1)
    return np.stack([y * np.sqrt((1 - k) / 2), y * np.sqrt((1 + k) / 2)], 1) * 1.414


@sound
def car_pass(seconds=1.5, at=.95, low=95, high=175):
    """a car comes and passes the lens at second `at`: louder, then deeper"""
    u = sec(seconds)
    y = motor(u, [(0, low), (at - .02, high), (at + .05, high * .73), (seconds, low * 1.1)]) * env(u, (0, .05), (at * .63, .2), (at - .03, .95), (at + .07, .75), (seconds, 0))
    w = noise(len(u), 150, 5000) * env(u, (0, 0), (at * .73, .08), (at, 1), (at + .17, .3), (seconds, 0))
    return loud(pan(y * .8 + w, env(u, (0, -.1), (at - .1, -.2), (at + .1, .7), (seconds, .5))))


@sound
def car_ride(seconds=1.0, low=130, high=172):
    """at the side of a driving car: motor and wind"""
    u = sec(seconds)
    return loud(motor(u, [(0, low), (seconds * .7, high), (seconds * .74, high * .7), (seconds, low)]) + .8 * noise(len(u), 100, 1400)) * env(u, (0, .8), (seconds - .05, .9), (seconds, 0))


@sound
def skid(seconds=1.1):
    """tyres that slide to a stop"""
    u = sec(seconds)
    w = 1 + .05 * np.cumsum(rng.standard_normal(len(u))) / np.sqrt(np.arange(1, len(u) + 1))
    y = sum(g * np.sin(2 * np.pi * np.cumsum(f * w * (1 + .012 * np.sin(2 * np.pi * 31 * u))) / R) for f, g in ((870, 1), (1310, .7), (1760, .45), (2650, .25)))
    y = y * (.6 + .4 * noise(len(u), 20, 120)) + .8 * noise(len(u), 900, 3200)
    return loud(y) * env(u, (0, .2), (seconds * .13, .85), (seconds * .6, .9), (seconds * .82, .15), (seconds, 0))


@sound
def hit(seconds=.5, pitch=70):
    """one blow: 55 for a title, 110 a car door, 170 a step, 260 a lock"""
    u = sec(seconds)
    return loud(np.sin(2 * np.pi * np.cumsum(pitch * .55 + pitch * np.exp(-u / .04)) / R) * np.exp(-u / (seconds / 4)) + .35 * noise(len(u), 60, 900) * np.exp(-u / .05))


@sound
def steps(seconds=1.3, every=.15, pitch=165):
    """feet: every .15 running, .5 walking; pitch 600 for heels"""
    y = np.zeros(int(seconds * R) + R)
    t = 0.0
    while t < seconds - .1:
        h = hit(.12, pitch + 40 * rng.random()) * (.6 + .4 * rng.random())
        i = int((t + rng.random() * every * .15) * R)
        y[i:i + len(h)] += h
        t += every
    return loud(y[:int(seconds * R)])


@sound
def whoosh(seconds=.4, low=300, high=6000, peak=.6):
    """air of a fast move; the loudest moment lies at `peak` of its length"""
    u = sec(seconds)
    return noise(len(u), low, high) * env(u, (0, 0), (seconds * peak, 1), (seconds, 0))


@sound
def riser(seconds=.55):
    """a breath backwards, for the moment before the blast or the drop"""
    u = sec(seconds)
    return noise(len(u), 400, 8000) * (u / u[-1]) ** 4


@sound
def blast(seconds=3.4):
    """an explosion with things that fall afterwards"""
    u = sec(seconds)
    low = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-u / .14)) / R) * np.exp(-u / .65)
    y = np.stack([low + .85 * (noise(len(u), 40, 3500) * np.exp(-u / .38) + .5 * noise(len(u), 30, 500) * np.exp(-u / 1.0)) for _ in (0, 1)], 1)
    for _ in range(26):
        h, i = hit(.08, 500 + 1500 * rng.random()), int((.5 + rng.random() * (seconds - 1.2)) * R)
        y[i:i + len(h)] += pan(h, rng.random() * 1.6 - .8)[:len(y) - i] * (.08 + .1 * rng.random())
    return loud(y)


@sound
def siren(seconds=2.5):
    """a police car that comes from the right and is gone to the left"""
    u = sec(seconds)
    f = 780 + 420 * np.abs(((u * 3.1) % 1) * 2 - 1)
    return pan(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / R)) * env(u, (0, .2), (seconds * .4, 1), (seconds * .55, .8), (seconds, 0)), env(u, (0, .6), (seconds * .4, .2), (seconds * .55, -.6), (seconds, -.6)))


@sound
def beep(seconds=.06, pitch=1850):
    u = sec(seconds)
    return np.sin(2 * np.pi * pitch * u) * env(u, (0, 0), (.003, 1), (seconds - .01, 1), (seconds, 0))


@sound
def countdown(seconds=.5, pitch=2480):
    """beeps closer and closer together"""
    y = np.zeros(int(seconds * R) + R)
    for k in (0, .36, .62, .80, .92):
        b, i = beep(.055, pitch), int(k * seconds * R)
        y[i:i + len(b)] += b
    return y[:int(seconds * R)]


@sound
def click(seconds=.05, low=1500, high=9000):
    """a switch, a pin of a lock, a change of camera (low 1200, seconds .09)"""
    u = sec(seconds)
    return noise(len(u), low, high) * np.exp(-u / (seconds / 5))


@sound
def hum(seconds=1.0, pitch=100):
    """a security camera or a machine that stands by; keep it very low"""
    u = sec(seconds)
    return loud(np.sin(2 * np.pi * pitch * u) * .5 + .3 * noise(len(u), 2000, 7000))


@sound
def rotors(seconds=.5, pitch=228):
    """a small drone"""
    u = sec(seconds)
    return loud((np.sin(2 * np.pi * pitch * u) + .6 * np.sin(2 * np.pi * pitch * 2.004 * u) + .5 * np.sin(2 * np.pi * (pitch + 3) * u)) * (1 + .3 * np.sin(2 * np.pi * 27 * u)))


@sound
def crowd(seconds=1.0):
    """voices without words"""
    u = sec(seconds)
    return loud(sum(noise(len(u), f, f * 1.6) * (.5 + .5 * np.sin(2 * np.pi * (2.1 + i * .7) * u + i)) for i, f in enumerate((320, 480, 700, 1100)))) * env(u, (0, .5), (seconds * .8, .8), (seconds, 0))


@sound
def weld(seconds=1.2):
    """a torch"""
    u = sec(seconds)
    return loud((np.sin(2 * np.pi * 100 * u) * .4 + noise(len(u), 1200, 8000)) * (.55 + .45 * (noise(len(u), 5, 40) > 0))) * env(u, (0, 0), (seconds * .2, .9), (seconds * .9, .8), (seconds, 0))


@sound
def servo(seconds=.4, rattle=34):
    """a small motor inside a machine: notes that are counted, a card that is drawn in"""
    u = sec(seconds)
    return noise(len(u), 700, 3800) * (.5 + .5 * (np.sin(2 * np.pi * rattle * u) > 0)) * env(u, (0, 0), (.04, 1), (seconds - .1, 1), (seconds, 0))


@sound
def paper(seconds=.18):
    """notes, a page"""
    u = sec(seconds)
    return loud(noise(len(u), 1800, 8000) * np.abs(np.sin(2 * np.pi * 21 * u)) * np.exp(-u / (seconds * .5)))


@sound
def slide(seconds=.36):
    """a drawer"""
    u = sec(seconds)
    return noise(len(u), 250, 2200) * env(u, (0, 0), (seconds * .28, 1), (seconds * .83, .7), (seconds, 0))


def write(path, x):
    x = np.clip(np.asarray(x, np.float32), -1, 1)
    x = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
        w.writeframes((x * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    import os
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    os.makedirs(sys.argv[1], exist_ok=True)
    for n, f in SOUNDS.items():
        x = f()
        assert np.isfinite(x).all() and .3 < np.abs(x).max() < 1.6, n
        write(os.path.join(sys.argv[1], n + '.wav'), x * .8)
        print(f'{n:10s} {len(x) / R:.2f} s  {(f.__doc__ or "").strip().splitlines()[0] if f.__doc__ else ""}')
