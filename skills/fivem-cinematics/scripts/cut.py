"""Cuts the film: python cut.py edit.json film.mp4 [--draft]

Every shot was recorded in slow motion: `slow` recorded pictures become one picture of the film, their mean. That is a real motion blur, and an even
movement. Shots are rendered one by one, several at once, and kept in a folder beside edit.json; a second run only renders what has changed.
--draft: a quarter of the size, for looking.

edit.json (see assets/edit.example.json)
  fps, size, bpm            of the film; places are given in beats, `beats: [from, to]`, or in seconds with `at: [from, to]`
  crop, crop_y              1.08 enlarges a little, so that the picture counter and the mark of FiveM at the upper edge are cut off
  takes                     { "A": "take_a.shots.json" }                                         (find_shots.py)
  cuts                      in order: { shot, take, beats, skip, look, bright }                  skip = pictures of the film left out in front
      look                  night | day | plain | cctv | heat | phone
      heat                  two takes of the same camera: `shot` in normal light, `warm` the same with the heat vision of the game
      phone                 a piece of the shot in an upright phone: `centre` 0..1 = what is in the middle; the street behind it is out of focus
  overlays                  { frames: "ov/title_%04d.png", count, beats, fade }                  the last picture stays until the end
  sound                     a wav that is as long as the film                                    (mix.py)
"""
import hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from cinelib import load, run

GLOW = 'format=gbrp,split[ga][gb];[gb]lutrgb=r=\'clip((val-165)*2.4,0,255)\':g=\'clip((val-165)*2.4,0,255)\':b=\'clip((val-165)*2.4,0,255)\',gblur=sigma={s}[gc];[ga][gc]blend=all_mode=screen:all_opacity={o}'


def look(name, bright, k):
    g = f'eq=gamma={bright}'
    if name == 'night':
        return f'{g}:contrast=1.06:brightness=0.035:saturation=1.25,vignette=angle=PI/7,' + GLOW.format(s=26 * k, o=.30)
    if name == 'day':
        return f'{g}:contrast=1.07:saturation=1.22,vignette=angle=PI/8'
    if name == 'cctv':
        return f'{g}:contrast=1.14:saturation=0.32,colorbalance=rm=-0.05:gm=0.05:bm=-0.03,vignette=angle=PI/5.5'
    if name == 'plain':
        return g
    sys.exit(f'there is no look called {name}')


def chain(shot, skip, n, W, H, crop, crop_y, wide=None):
    """recorded pictures -> pictures of the film"""
    v = shot['slow']
    size = wide or (W, H)
    blur = f'tmix=frames={v}:weights={"|".join(["1"] * v)},' .replace('|', ' ') if v > 1 else ''
    return f"trim=end_frame={n * v},{blur}select='eq(mod(n,{v}),{v - 1})',setpts=N/(FRAME_RATE*TB),crop=iw/{crop}:ih/{crop}:(iw-ow)/2:(ih-oh)*{crop_y},scale={size[0]}:{size[1]}:flags=lanczos"


def segment(c, E, takes, W, H, k, out):
    fps, (f, n) = E['fps'], c['frames']
    crop, crop_y = E.get('crop', 1.08), E.get('crop_y', .97)
    def source(name):
        t = takes[c['take']]
        if name not in t['shots']:
            sys.exit(f"take {c['take']} has no shot {name}; it has {', '.join(t['shots'])}")
        s = t['shots'][name]
        need, have = (c.get('skip', 0) + n) * s['slow'], s['count']
        if need > have + s['slow']:
            sys.exit(f"{name}: {n} pictures and {c.get('skip', 0)} left out in front need {need} recorded ones, there are {have}. Shorten it or leave out less.")
        first = s['first'] + c.get('skip', 0) * s['slow']
        return s, ['-ss', f"{max(0, first - .5) / t['fps']:.6f}", '-i', t['video']]
    s, src = source(c['shot'])
    name, bright = c.get('look', 'plain'), c.get('bright', 1.0)
    base = chain(s, 0, n, W, H, crop, crop_y)
    if name == 'heat':
        s2, src2 = source(c['warm'])
        graph = (f"[0:v]{base},hue=s=0,eq=gamma={bright}:contrast=1.12,format=gbrp[a];[1:v]{chain(s2, 0, n, W, H, crop, crop_y)},hue=s=0,format=gbrp,"
                 f"lutrgb=r='clip((val-60)*3,0,255)':g='clip((val-60)*3,0,255)':b='clip((val-60)*3,0,255)'[b];[a][b]blend=all_mode=screen,vignette=angle=PI/6[v]")
        src = src + src2
    elif name == 'phone':
        ph, pw = round(H * .926) // 2 * 2, round(H * .519) // 2 * 2  # the screen of the phone
        x = c.get('centre', .5)
        graph = (f"[0:v]{chain(s, 0, n, W, H, crop, crop_y)},split[a][b];[a]scale=iw*1.35:-2,crop={W}:{H},gblur=sigma={42 * k},eq=gamma=1.0:brightness=-0.03:saturation=1.1[bg];"
                 f"[b]scale=-2:{ph * 112 // 100 // 2 * 2},crop={pw}:{ph}:'min(max(iw*{x}-ow/2,0),iw-ow)':(ih-oh)/2,eq=gamma={bright}:contrast=1.08:saturation=1.15[in];[bg][in]overlay=(W-w)/2:(H-h)/2[v]")
    else:
        graph = f'[0:v]{base},{look(name, bright, k)}[v]'
    run([*src, '-filter_complex', graph + f';[v]fps={fps},format=yuv420p[o]', '-map', '[o]', '-an', '-frames:v', n, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 10, '-g', 30,
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], c['shot'])


def frames(o, E):
    beat = lambda b: round(b * 60 / E['bpm'] * E['fps'])
    a, b = (beat(o['beats'][0]), beat(o['beats'][1])) if 'beats' in o else (round(o['at'][0] * E['fps']), round(o['at'][1] * E['fps']))
    if b <= a:
        sys.exit(f'nothing between {a} and {b}: {o}')
    return a, b - a


def main(path, out, draft=False):
    E, here = load(path), os.path.dirname(os.path.abspath(path))
    at = lambda p: p if os.path.isabs(p) else os.path.join(here, p)
    E.setdefault('fps', 60)
    W, H = E.get('size', [1920, 1080])
    if draft:
        W, H = W // 4 * 2 // 2, H // 4 * 2 // 2
        W, H = W // 2 * 2, H // 2 * 2
    k = H / 1080
    takes = {n: load(at(p)) for n, p in E['takes'].items()}
    end = 0
    for c in E['cuts']:
        c['frames'] = frames(c, E)
        if c['frames'][0] != end:
            sys.exit(f"{c['shot']} begins at picture {c['frames'][0]}, but the shot before it ends at {end}")
        end = sum(c['frames'])
    keep = os.path.join(here, '.cut')
    os.makedirs(keep, exist_ok=True)
    jobs = []
    with open(os.path.abspath(__file__), 'rb') as me:
        mine = me.read()
    for c in E['cuts']:
        t = takes[c['take']]
        key = hashlib.sha1(json.dumps([c, W, H, E['fps'], E.get('crop'), E.get('crop_y'), t['video'], t['shots'].get(c['shot']), t['shots'].get(c.get('warm'))], sort_keys=True).encode() + mine).hexdigest()[:16]
        c['file'] = os.path.join(keep, f"{c['shot']}_{key}.mp4")
        if not os.path.exists(c['file']):
            jobs.append(c)
    def one(c):
        part = c['file'][:-4] + '.part.mp4'
        segment(c, E, takes, W, H, k, part)
        os.replace(part, c['file'])
        print('rendered', c['shot'], flush=True)
    with ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 4) // 4))) as ex:
        list(ex.map(one, jobs))
    listing = os.path.join(keep, 'list.txt')
    with open(listing, 'w', encoding='utf-8', newline='\n') as f:
        for c in E['cuts']:
            f.write("file '%s'\n" % c['file'].replace('\\', '/').replace("'", "'\\''"))
    args, graph, last = ['-f', 'concat', '-safe', 0, '-i', listing], [], '0:v'
    fps = E['fps']
    for i, o in enumerate(E.get('overlays', []), 1):
        f, n = frames(o, E)
        args += ['-framerate', fps, '-start_number', 0, '-i', at(o['frames'])]
        count = min(n, o.get('count', n))
        fade = o.get('fade', 0)
        out_ = f",fade=t=out:st={(n - fade) / fps:.4f}:d={fade / fps:.4f}:alpha=1" if fade else ''
        graph.append(f"[{i}:v]trim=end_frame={count},tpad=stop_mode=clone:stop={n - count},scale={W}:{H},format=rgba{out_},setpts=PTS+{f / fps:.6f}/TB[o{i}]")
        graph.append(f"[{last}][o{i}]overlay=eof_action=pass:enable='between(n,{f},{f + n - 1})'[v{i}]")
        last = f'v{i}'
    graph.append(f'[{last}]format=yuv420p[out]')
    sound = E.get('sound')
    if sound:
        args += ['-i', at(sound)]
    run([*args, '-filter_complex', ';'.join(graph), '-map', '[out]', *(['-map', f"{len(E.get('overlays', [])) + 1}:a", '-c:a', 'aac', '-b:a', '256k'] if sound else []),
         '-frames:v', end, '-r', fps, '-c:v', 'libx264', '-preset', 'veryfast' if draft else 'slow', '-crf', 24 if draft else 16, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
         '-movflags', '+faststart', '-t', f'{end / fps:.4f}', out], 'the whole film')
    print(f'{out}: {end} pictures, {end / fps:.2f} s, {len(E["cuts"])} shots, {len(jobs)} rendered anew')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 2:
        sys.exit(__doc__)
    main(*a, draft='--draft' in sys.argv)
