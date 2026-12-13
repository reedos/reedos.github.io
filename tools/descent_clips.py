"""Turn rendered frames into the hero's looping clips and their stills (assets/descent/).

    python tools/descent_clips.py <frames_dir> [<frames_dir> ...] [--only grid,rack] [--loop 210] [--fade 24] [--out <folder>]

The folders hold one PNG per frame, named <shot>.<frame, four digits>.png, for the shots in SHOTS below: each
scene once at 1920 x 1080 and once at 1080 x 1920 (the wide and tall renders may be in separate folders). The camera in every shot runs a closed path of --loop frames
and then carries on for --fade more, so frame loop + i has the camera of frame i. The clip is frames 0 to loop - 1,
with its first --fade frames blended from the overrun: the camera never jumps at the join, and whatever moves on its
own clock (the power pulses, people, trucks) dissolves across it.

Written per scene: <name>-1920.mp4, <name>-1280.mp4, <name>-portrait-720.mp4, and the clip's first frame as
<name>-1920.{avif,webp,jpg}, <name>-1280.{avif,webp}, <name>-portrait-720.{avif,webp}. Needs ffmpeg on the PATH and
Pillow 11.3 or later (for AVIF). Nothing here carries metadata: the stills are saved without EXIF and the clips
without tags."""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'descent'
FPS = 30
# scene name on the site: (wide shot, tall shot)
SHOTS = {
    'grid': ('H_grid_w', 'H_grid_t'),
    'campus': ('H_campus_w', 'H_campus_t'),
    'hall': ('H_hall_w', 'H_hall_t'),
    'rack': ('H_rack_w', 'H_rack_t'),
    'tray': ('H_tray_w', 'H_tray_t'),
    'gpu': ('H_gpu_w', 'H_gpu_t'),
    'module': ('H_module_w', 'H_module_t'),
    'cpo': ('H_cpo_w', 'H_cpo_t'),
}


def loop_frames(src, shot, loop, fade, work):
    """Link or blend the clip's frames into work/ as 0000.png onward; return the first frame's path."""
    work.mkdir(parents=True, exist_ok=True)
    for i in range(loop):
        a = src / f'{shot}.{i:04d}.png'
        dst = work / f'{i:04d}.png'
        if i < fade:
            b = src / f'{shot}.{loop + i:04d}.png'
            k = i / fade
            k = k * k * (3 - 2 * k)   # the overrun gives way to the take's own frame
            with Image.open(b) as over, Image.open(a) as own:
                Image.blend(over.convert('RGB'), own.convert('RGB'), k).save(dst)
        else:
            try:
                dst.hardlink_to(a)
            except OSError:
                shutil.copyfile(a, dst)
    return work / '0000.png'


def encode(work, dst, width, height, crf):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', str(work / '%04d.png'),
           '-vf', f'scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p',
           '-c:v', 'libx264', '-preset', 'veryslow', '-profile:v', 'high', '-crf', str(crf), '-g', str(FPS * 2),
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
           '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', '-an', str(dst)]
    subprocess.run(cmd, check=True)
    return dst.stat().st_size


def stills(first, name, tall, out):
    with Image.open(first) as im:
        im = im.convert('RGB')
        if tall:
            small = im.resize((720, 1280), Image.LANCZOS)
            small.save(out / f'{name}-portrait-720.webp', quality=82, method=6)
            small.save(out / f'{name}-portrait-720.avif', quality=62, speed=2)
            return
        im.save(out / f'{name}-1920.jpg', quality=84, optimize=True, progressive=True)
        im.save(out / f'{name}-1920.webp', quality=82, method=6)
        im.save(out / f'{name}-1920.avif', quality=62, speed=2)
        small = im.resize((1280, 720), Image.LANCZOS)
        small.save(out / f'{name}-1280.webp', quality=82, method=6)
        small.save(out / f'{name}-1280.avif', quality=62, speed=2)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('frames_dir', type=Path, nargs='+')
    ap.add_argument('--only', default='')
    ap.add_argument('--loop', type=int, default=210)
    ap.add_argument('--fade', type=int, default=24)
    ap.add_argument('--crf', type=int, default=24)
    ap.add_argument('--out', type=Path, default=OUT, help='where to write (default: assets/descent)')
    args = ap.parse_args()
    names = [n for n in SHOTS if not args.only or n in args.only.split(',')]
    args.out.mkdir(parents=True, exist_ok=True)
    for name in names:
        for shot, tall in zip(SHOTS[name], (False, True)):
            counts = {d: len(list(d.glob(f'{shot}.*.png'))) for d in args.frames_dir}
            src = max(counts, key=counts.get)
            if not counts[src]:
                print(f'{shot}: no frames given, left as it is', flush=True)
                continue
            if counts[src] < args.loop + args.fade:
                sys.exit(f'{shot}: {counts[src]} frames in {src}, need {args.loop + args.fade}')
            with tempfile.TemporaryDirectory(prefix='descent_', dir=src) as tmp:
                work = Path(tmp)
                first = loop_frames(src, shot, args.loop, args.fade, work)
                with Image.open(first) as im:
                    size = im.size
                want = (1080, 1920) if tall else (1920, 1080)
                if size != want:
                    sys.exit(f'{shot}: frames are {size}, expected {want}')
                stills(first, name, tall, args.out)
                if tall:
                    sizes = [(f'{name}-portrait-720.mp4', 720, 1280, args.crf)]
                else:
                    sizes = [(f'{name}-1920.mp4', 1920, 1080, args.crf + 1), (f'{name}-1280.mp4', 1280, 720, args.crf)]
                for file, w, h, crf in sizes:
                    n = encode(work, args.out / file, w, h, crf)
                    print(f'{file}: {n / 1e6:.2f} MB', flush=True)


if __name__ == '__main__':
    main()
