"""Shared by the scripts: finding ffmpeg, reading video as small grey pictures. Standard library only."""
import json, os, shutil, subprocess, sys


def tool(name):
    """ffmpeg or ffprobe: from FFMPEG_DIR, or from the PATH"""
    folder = os.environ.get('FFMPEG_DIR')
    found = shutil.which(name, path=folder) if folder else None
    found = found or shutil.which(name)
    if not found:
        sys.exit(f'{name} was not found. Install FFmpeg (https://ffmpeg.org/download.html), or set FFMPEG_DIR to the folder that holds it.')
    return found


def probe(video):
    """width, height, pictures a second, seconds"""
    r = subprocess.run([tool('ffprobe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', video],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'cannot read {video}: {r.stderr.strip()}')
    j = json.loads(r.stdout)
    s = j['streams'][0]
    a, b = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(a) / float(b), float(j['format']['duration'])


def grey(video, w, h, before=''):
    """every picture of the video as w * h bytes"""
    p = subprocess.Popen([tool('ffmpeg'), '-v', 'error', '-i', video, '-an', '-vf', f'{before}scale={w}:{h}:flags=area,format=gray', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)  # the last picture of a recording that was ended hard is often broken
    while True:
        b = p.stdout.read(w * h)
        if len(b) < w * h:
            break
        yield b
    p.wait()


def run(args, what):
    """runs ffmpeg and stops with its message when it fails"""
    r = subprocess.run([tool('ffmpeg'), '-hide_banner', '-v', 'error', '-y', *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'{what}: ffmpeg failed\n{r.stderr.strip()[-1500:]}')
    return r


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return json.load(f)


def save(path, data):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=1)
        f.write('\n')
