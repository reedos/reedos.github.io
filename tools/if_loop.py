"""Join rendered shots into the Intelligence Factory card's loop (assets/intelligence-factory/).

    python tools/if_loop.py <frames_dir> <schedule.json> [--dissolve 8] [--fade 9] [--poster <shot>:<share>] [--crf 28] [--out <folder>]

<frames_dir> holds one 1920 x 1080 PNG per frame, named <shot>.<frame, four digits>.png. The schedule lists the shots
in order: [{"shot", "frames", "level" (1 to 6), "layer" (power|data|heat), "cut": true (a hard cut into this shot;
otherwise the shot before dissolves into it over --dissolve frames)}]. The middle 1440 x 1080 of each frame is kept
(the card is 4:3). The first and last --fade frames fade from and to black, so the loop's own join is a dip to black.

Writes if-loop.mp4, if-loop.webm and if-poster.webp, and prints the loop's length and the time each level and layer
starts, as the TIMELINE and LOOP that main.js keeps beside the card's labels. Needs ffmpeg on the PATH."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'intelligence-factory'
FPS = 30
CROP = (240, 0, 1680, 1080)
SIZE = (1200, 900)


def load(src, shot, f):
    with Image.open(src / f'{shot}.{f:04d}.png') as im:
        return im.convert('RGB').crop(CROP)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('frames_dir', type=Path)
    ap.add_argument('schedule', type=Path)
    ap.add_argument('--dissolve', type=int, default=8)
    ap.add_argument('--fade', type=int, default=9)
    ap.add_argument('--poster', default='', help='the poster frame, as <shot>:<share of the way through it>, e.g. L_gpu_power:0.7 '
                                                 '(default: the middle of the last shot)')
    ap.add_argument('--crf', type=int, default=28, help='x264 quality, lower is better and larger (default 28: about 2 Mbit/s '
                                                        'on the 12/12/2026 film); the WebM is made to come out no larger')
    ap.add_argument('--out', type=Path, default=OUT, help='where to write (default: assets/intelligence-factory)')
    args = ap.parse_args()
    out = args.out
    shots = json.loads(args.schedule.read_text(encoding='utf-8'))
    src = args.frames_dir
    for s in shots:
        have = len(list(src.glob(f"{s['shot']}.*.png")))
        if have < s['frames']:
            sys.exit(f"{s['shot']}: {have} frames in {src}, need {s['frames']}")
    black = Image.new('RGB', (CROP[2] - CROP[0], CROP[3] - CROP[1]))
    timeline, starts, n = [], {}, 0
    with tempfile.TemporaryDirectory(prefix='ifloop_', dir=src) as tmp:
        work = Path(tmp)
        for k, s in enumerate(shots):
            d = 0 if k == 0 or s.get('cut') else args.dissolve
            prev = shots[k - 1] if k else None
            start = n - d   # this shot's first frame lands on the loop here; its first d frames ride over the shot before
            timeline.append((round((start + d / 2) / FPS, 2), s['level'], s['layer']))
            starts[s['shot']] = start
            for f in range(s['frames']):
                im = load(src, s['shot'], f)
                at = start + f
                if f < d:   # the tail of the shot before gives way
                    under = Image.open(work / f'{at:04d}.png')
                    q = (f + 1) / (d + 1)
                    im = Image.blend(under, im, q * q * (3 - 2 * q))
                im.save(work / f'{at:04d}.png', compress_level=1)
            n = start + s['frames']
        for f in range(args.fade):   # dip to black across the loop's join
            q = f / args.fade
            for at, k in ((f, q), (n - 1 - f, q)):
                p = work / f'{at:04d}.png'
                Image.blend(black, Image.open(p), k * k * (3 - 2 * k)).save(p, compress_level=1)
        out.mkdir(parents=True, exist_ok=True)
        common = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', str(work / '%04d.png'),
                  '-vf', f'scale={SIZE[0]}:{SIZE[1]}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p',
                  '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                  '-map_metadata', '-1', '-fflags', '+bitexact', '-an']
        subprocess.run(common + ['-c:v', 'libx264', '-preset', 'veryslow', '-profile:v', 'high', '-crf', str(args.crf),
                                 '-g', str(FPS * 2), '-movflags', '+faststart', str(out / 'if-loop.mp4')], check=True)
        subprocess.run(common + ['-c:v', 'libvpx-vp9', '-crf', str(args.crf + 16), '-b:v', '0', '-row-mt', '1', '-deadline', 'good',
                                 '-cpu-used', '1', '-g', str(FPS * 4), str(out / 'if-loop.webm')], check=True)
        last = shots[-1]
        at = n - last['frames'] // 2
        if args.poster:
            shot, share = args.poster.rsplit(':', 1)
            at = starts[shot] + round(float(share) * (next(s['frames'] for s in shots if s['shot'] == shot) - 1))
        Image.open(work / f'{at:04d}.png').resize(SIZE, Image.LANCZOS).save(out / 'if-poster.webp', quality=84, method=6)
    for name in ('if-loop.mp4', 'if-loop.webm', 'if-poster.webp'):
        print(f'{name}: {(out / name).stat().st_size / 1e6:.2f} MB')
    print(f'LOOP = {n / FPS:.2f} ({n} frames); poster at {at / FPS:.2f} s')
    print('TIMELINE = [' + ', '.join(f"[{t}, {lv}, '{ly}']" for t, lv, ly in timeline) + ']')


if __name__ == '__main__':
    main()
