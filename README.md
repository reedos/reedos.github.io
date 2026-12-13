# Reedos.dev

Reed Cameron Osaki's personal site: https://reedos.dev/

Static HTML, one stylesheet, and a few small scripts. No build step. GitHub Pages
publishes the root of `main` at [reedos.dev](https://reedos.dev/), and search indexing
is enabled. The page loads Cloudflare Web Analytics from
`static.cloudflareinsights.com`; it is not an offline-only page. The beacon is
configured in `index.html` and `404.html`.

## Preview locally

```sh
python -m http.server 8000
```

Then open http://localhost:8000.

## Files

- `index.html`: the page.
- `styles.css`: all styling. Two type families: Barlow Condensed for display and
  Manrope for everything else.
- `main.js`: the hero's scroll sequence, theme, phone menu, the Signal Lab filter
  demonstration, the Smith chart, layer animations, the wildlife strip, and playback
  controls for the project videos.
- `404.html`: the error page.
- `assets/`: photographs, project previews, and fonts.
- `assets/descent/`: the eight Unreal Engine scenes of The Intelligence Factory that the
  hero scrolls through, each a still with a short looping clip, in a wide framing and a
  tall one for phones. See the folder's README for what each one shows and how they
  are made.
- `assets/intelligence-factory/`: the loop on The Intelligence Factory's project card,
  rendered in Unreal Engine on the same Vera Rubin 100 MW preset: one move per level,
  from the grid down to the GPU package. `tools/if_loop.py` joins the rendered shots and
  prints the times that `main.js` keeps for the card's level labels.
- `assets/wildlife/`: the photographs in the wildlife strip. See the folder's README.
- `assets/hero/`: exports of Reed's mountain photograph, which opens the wildlife
  section, and the share card.
- `assets/project-videos/`: muted Photon to Photo and Guardian Ring previews from the
  October 2026 portfolio reel. They play only on screen, with pause controls and
  reduced-motion support. See the folder's README for capture and export details.

## Motion and interaction

Everything that moves is an enhancement. With reduced motion the hero stills
cross-fade and its clips stay unfetched, sections appear without easing in, and the
demonstrations and videos wait for a press on Play. The hero's clips and the factory
card's film also wait, unfetched, when the browser asks to save data, and each has its
own pause button. Without JavaScript the hero is a single still and every link and
paragraph is still there.

Two demonstrations take input directly: drag across the lower Signal Lab plot to move
the filter cutoff, and drag the Smith chart marker (or use the arrow keys on it) to
place a load.

## Licenses

The fonts are under the SIL Open Font License; each license file sits next to its font in
`assets/fonts/`. The Signal Lab demonstration uses DSP code from
[reedos/ee-labs](https://github.com/reedos/ee-labs) under the MIT License
(`assets/previews/EE-Labs-MIT.txt`).

## Local link and media checks

Run `python tools/check_site.py` before publishing. CI runs the same offline
check on pushes and pull requests, covering HTML links, images, responsive image
sources, video files/posters and CSS assets in this repository. External sites
and separately deployed projects need their own live checks.
Preserve `tools/`, `.github/` and this README when copying generated output.

## Media tools

- `tools/descent_clips.py`: turns rendered frames into the hero's clips and stills.
- `tools/if_loop.py`: joins rendered shots into the project card's loop.

Both need `ffmpeg` on the PATH and Pillow. Neither runs in CI.
