"""Films while the game stays in the background: starts OBS, waits until it has really caught the game, plays the film in cinekit, stops OBS, finds the shots.

  python film.py --resource <server>/resources/cinekit --film example --recordings <folder of OBS> --take take_a.shots.json
        [--shots a,b] [--slow 1]           --slow 1 is a rehearsal at normal speed
        [--obs <obs64.exe>] [--profile Cine] [--collection Cine]
        [--manual]                         does not touch OBS: you start and stop the recording yourself

Needs in the server.cfg of a DEVELOPMENT server:   set cinekit_files true     add_ace group.admin command.cine allow     ensure cinekit
Needs in OBS: a scene with one Game Capture of the FiveM window, 60 pictures a second, and Hybrid MP4 or MKV as recording format, because OBS is ended hard
(a plain MP4 cannot be opened after that).
"""
import argparse, glob, json, os, subprocess, sys, time
import find_shots


def newest(folder, since):
    v = [p for e in ('mp4', 'mkv', 'mov') for p in glob.glob(os.path.join(glob.escape(folder), f'*.{e}')) if os.path.getmtime(p) > since]
    return max(v, key=os.path.getmtime) if v else None


class Obs:
    """OBS writes into its log when it has caught the game; without that the recording would be black"""
    def __init__(self, a):
        self.a, self.p = a, None
        self.home = os.path.join(os.environ.get('APPDATA', ''), 'obs-studio')

    def marks(self):
        return set(glob.glob(os.path.join(self.home, '.sentinel', '*')))

    def log(self, since):
        logs = [p for p in glob.glob(os.path.join(self.home, 'logs', '*.txt')) if os.path.getmtime(p) > since]
        if not logs:
            return ''
        with open(max(logs, key=os.path.getmtime), encoding='utf-8', errors='replace') as f:
            return f.read()

    def start(self):
        for n in range(3):
            if n:
                print('OBS did not catch the game, once more in 12 seconds')  # the hook in the game needs that long to let go
                time.sleep(12)
            self.before, since = self.marks(), time.time() - 1
            args = [self.a.obs, '--startrecording', '--minimize-to-tray']
            for k in ('profile', 'collection'):
                if getattr(self.a, k):
                    args += [f'--{k}', getattr(self.a, k)]
            self.p = subprocess.Popen(args, cwd=os.path.dirname(self.a.obs), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            end = time.time() + 14
            while time.time() < end:
                time.sleep(.5)
                t = self.log(since)
                if 'capture successful' in t and 'Recording Start' in t:
                    time.sleep(1)
                    return
            self.stop()
        sys.exit('OBS cannot catch the game. Is FiveM running, not minimized, and does the Game Capture of the scene name its window?')

    def stop(self):
        if not self.p:
            return
        self.p.kill()  # only the one that was started here
        self.p.wait()
        self.p = None
        time.sleep(1)
        for m in self.marks() - self.before:  # the mark of this unclean end; with it the next OBS would wait in a dialog
            try:
                os.remove(m)
            except OSError:
                pass


def ask(a, limit):
    out = os.path.join(a.resource, 'out')
    os.makedirs(out, exist_ok=True)
    key, last = f'{time.time():.3f}', os.path.join(out, 'last.json')
    q = {'id': key, 'film': a.film, 'shots': a.shots, 'slow': a.slow}
    with open(os.path.join(out, 'request.json'), 'w', encoding='utf-8') as f:
        json.dump({k: v for k, v in q.items() if v is not None}, f)
    end = time.time() + limit
    while time.time() < end:
        time.sleep(.5)
        try:
            with open(last, encoding='utf-8') as f:
                r = json.load(f)
            if r.get('id') == key:
                return r['result'], last
        except (OSError, ValueError):
            pass
    sys.exit('no answer from the game. Is cinekit started, is cinekit_files true, and are you in the server with the permission command.cine?')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ('resource', 'film'):
        p.add_argument('--' + n, required=True)
    for n in ('shots', 'recordings', 'take', 'profile', 'collection'):
        p.add_argument('--' + n)
    p.add_argument('--slow', type=float)
    p.add_argument('--limit', type=float, default=900, help='seconds to wait for the game')
    p.add_argument('--obs', default=r'C:\Program Files\obs-studio\bin\64bit\obs64.exe')
    p.add_argument('--manual', action='store_true')
    a = p.parse_args()
    if not a.manual and not (a.recordings and os.path.exists(a.obs)):
        sys.exit('give --recordings and --obs, or --manual')
    obs, since = Obs(a), time.time() - 1
    try:
        if not a.manual:
            obs.start()
        r, log = ask(a, a.limit)
        time.sleep(3)  # what is still in the encoder has to reach the disk
    finally:
        obs.stop()
    for s in r.get('shots', []):
        print(f"{s['name']:14s} {s['len']:.2f} s, {s['slow']:g} times slower, {s['ms'] / 1000:.1f} s recorded")
    for n in r.get('notes', []):
        print('note of the game:', n)
    if a.manual:
        return print('stop your recording, then: python find_shots.py <recording>', log, '<take>.shots.json')
    video = newest(a.recordings, since)
    if not video:
        sys.exit(f'no new recording in {a.recordings}')
    print(video)
    if a.take and r.get('shots'):
        find_shots.main(video, log, a.take)


if __name__ == '__main__':
    main()
