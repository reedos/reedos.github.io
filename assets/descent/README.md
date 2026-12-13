# Hero scenes

Eight scenes of The Intelligence Factory, rendered in Unreal Engine 5.9 on the Vera Rubin
100 MW preset. Six run from the grid down to a GPU with the power layer showing; two
more show the optics that carry the data, with the data layer showing. The hero moves
through them as the page scrolls. Each scene is a still with a short looping clip over
it.

| File     | Scale                    | Caption on the page              |
| -------- | ------------------------ | -------------------------------- |
| `grid`   | Scale across             | 345–500 kV · 2,000 km across     |
| `campus` | Grid & campus            | 345 kV · 1.6 km across           |
| `hall`   | Power room & data hall   | 415 V · 70 m across              |
| `rack`   | The rack                 | ≈50 V DC · 2.2 m tall            |
| `tray`   | Vera Rubin compute tray  | 12 V · 44 cm wide                |
| `gpu`    | GPU package & tokens     | ≈0.8 V · 12 cm view              |
| `module` | Pluggable optics         | 1.6 Tb/s · 11.6 cm long          |
| `cpo`    | Co-packaged optics       | 28.8 Tb/s · 18 optical engines   |

The first six names and scale lines are the Unreal project's own level captions for that
preset. The last two are its two Interconnects levels, with figures from their labels: a
1.6T switch module 11.6 cm long, and a co-packaged switch with 18 optical engines
carrying 28.8T.

The campus is filmed at golden hour, from near the ground at the hall's north-east
corner, with the sun low in the west. The other seven use the project's Cinematic look.

## Two framings

Every scene is filmed twice, with its own camera each time:

- **Wide**, 1920 × 1080, for screens wider than they are tall.
- **Tall**, 1080 × 1920, for phones held upright (`max-aspect-ratio: 9/10`). The camera
  stands further back and the whole subject sits in the middle three quarters of the
  frame's width, so a narrow phone shows all of it. This is a separate render, not a
  crop of the wide frame.

## Files per scene

- `*-1920.mp4`, `*-1280.mp4`: the wide clip. The page picks one by the width it is
  shown at.
- `*-portrait-720.mp4`: the tall clip, 720 × 1280.
- `*-1920.avif`, `*-1920.webp`, `*-1920.jpg`, `*-1280.avif`, `*-1280.webp`: the wide
  clip's first frame. The JPEG is the fallback.
- `*-portrait-720.avif`, `*-portrait-720.webp`: the tall clip's first frame.

The clips are H.264 with no sound, 7 seconds, 30 frames a second. Nothing carries
metadata.

## How a clip loops

The camera drifts round a closed path once every 210 frames and is filmed for 24 frames
more. `tools/descent_clips.py` blends those 24 into the clip's first 24, so the camera
never jumps where the clip repeats, and whatever moves on its own clock (the power
pulses) dissolves across the join. The people in the hall and the traffic on the campus
are left out of these clips because they would jump there.

## How the page uses them

`main.js` drives the sequence: each scene pushes in and dissolves into the next, using
only transform and opacity. A clip is fetched when its scene is on screen or next, and
plays only while its scene shows; the still is under it the whole time. The hero has a
Pause motion button. With reduced motion, or when the browser asks to save data, the
stills cross-fade and no clip is fetched until Play motion is pressed. Without
JavaScript the first still stands alone and the hero is one screen tall. The point each
scene zooms toward is set per frame in `index.html`: `--fx`, `--fy` for the wide framing
and `--tx`, `--ty` for the tall one. The section's `--scenes` count sets how far the hero
scrolls.

## Making them again

The shots are in the Unreal project, `Tools/if_build/showcase/portfolio_1212/`
(`make_shots.py` writes `hero_wide.json` and `hero_tall.json`). Render each with that
project's `Tools/film/film_shots.py`, the wide list at `--res 1920x1080` and the tall
one at `--res 1080x1920`. Then, from this repository:

```sh
python tools/descent_clips.py <wide frames folder> <tall frames folder>
```

It needs `ffmpeg` on the PATH and Pillow 11.3 or later.
