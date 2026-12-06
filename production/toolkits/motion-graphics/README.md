# Motion graphics toolkit — non-Codex agent start here

Self-contained, opt-in toolkit for premium procedural motion graphics, independent of existing Remotion, ASCII, automotive and YUNEX pipelines. No paid API, cloud renderer, secret or Codex is required. GitHub Actions minutes still apply.

## Quick start: actually render a video

From repository root, on a shell-enabled Linux machine with Node 22, Python 3, FFmpeg/ffprobe:
```sh
cd production/toolkits/motion-graphics
npm install --ignore-scripts
npx playwright install chromium
npm run preview
npm run render
```
Outputs: out/preview.mp4 (540x960, native 60 fps), out/master.mp4 (1080x1920, native 60 fps), and QA JSON + SHA-256. Both use the original three-second ORBITAL demo; silent by design. Browser software WebGL can be slow. For a different job, copy scene/ into a new isolated project or revise the scene in a dedicated branch; do not overwrite an approved master. Render CLI: node render.mjs --width 1080 --height 1920 --fps 60 --seconds 3 --out out/custom.mp4. Use even dimensions.

A GitHub-only agent can edit the source via the GitHub connector, push a dedicated branch, and use the opt-in **Motion graphics — native render** workflow on that branch (manual dispatch, or path-filtered push). GitHub Actions does the actual work. Do not claim a connector can execute a shell. Read the run logs, download artifact, inspect moving MP4 and then deliver. No publishing occurs automatically.

## Engine selection

| Engine | Use | Status |
|---|---|---|
| Three.js + GSAP + Playwright + FFmpeg | Default for this included runnable 3D UI/glow demo; deterministic time seeking | Source integrated; CI result required |
| HyperFrames | HTML-first motion graphics, complex scenes, visual QA, reference reconstruction | Pinned upstream source; optional install |
| GiveMotion | Alternative HTML/CSS/JS agent video engine, snapshots/checks/render | Pinned upstream source; optional install |
| Motion Canvas | Vector explainers and animated diagrams | Pinned upstream source; optional install |
| Skia Python | CPU procedural graphics and typography | Pinned upstream source; optional install |
| pmndrs postprocessing | Additional advanced effects for Three.js | Pinned upstream source; optional install; demo uses Three.js built-in bloom |
| Existing Remotion | React compositions, media/audio/captions; integrate only when requested | Existing root untouched |

See [ENGINES.md](ENGINES.md) for installation and upstream links. Source pins in tools.lock.json. Download only the engine needed, never bulk install into the root:
```sh
python fetch_tools.py --tool hyperframes --out /tmp/motion-hyperframes
```
This downloads an exact Git commit and records the source revision; it does not run upstream scripts or claim runtime validation. The separate source workflow can create an on-demand archive. Review licenses at the actual revision before public distribution. For npm engines, pin the exact release and keep the generated lockfile in your isolated project; this starter pins direct dependencies but has no committed transitive lockfile yet.

## Reusable components
- scene/effects.mjs: deterministic seeded randomness, smooth easing, Three.js orbit points, star field and ring geometry.
- scene/main.mjs: render-at-time contract, perspective UI, camera, emissive ring, real bloom, animated title and diagnostic cards.
- render.mjs: offline local server, headless Chromium frame capture at exact timestamps, H.264 encoding, technical validation and hash.
- verify.py: dimensions, FPS, exact decoded-frame count, H.264 pixel format, decode and optional audio check.
- [AGENTS.md](AGENTS.md): handoff, storyboard and review rules.

## Quality gate
Compare a moving 3–5 second preview before full renders. Native 60 means independently evaluated timestamps, not duplicated frames. Examine first/middle/last shots, real temporal motion, text clipping, excessive bloom, jagged edges, collisions, and audio when requested. Technical QA cannot establish artistic quality. Keep source + render commands + SHA + run/artifact IDs. Do not declare an engine tested just because its source was downloaded.

## Styling
For reference-style premium motion graphics: OLED-dark backgrounds, restrained cool highlights, believable depth, strong visual hierarchy, animated content inside the objects (not just camera movement), staggered timing, stable typography and a deliberate finish. Build the story before effects. Do not copy copyrighted logos or source assets without rights.