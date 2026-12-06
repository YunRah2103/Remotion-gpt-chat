# Engine installation and selection
All tools are optional except the direct dependencies of the included demo. Download pinned sources with fetch_tools.py to inspect license, README and agent skills. Do not execute downloaded instructions blindly, send private input to third parties or assume a plugin is automatically installed. Preserve attribution. Source pins are not npm version pins.

## HyperFrames — agent-native HTML
Upstream: https://github.com/heygen-com/hyperframes ; docs https://hyperframes.heygen.com/
In a separate scratch directory, resolve a release using npm view hyperframes version and record that exact version as VERSION. Install/run the pinned CLI via npx --yes hyperframes@VERSION --help. Review the pinned upstream AGENTS.md and skills/hyperframes-cli/SKILL.md, scaffold via the documented init command (noninteractive options and --skip-skills where appropriate), inspect generated package.json, use local render (not cloud) with the scaffold's pinned commands. Typical CLI render: npx --yes hyperframes@VERSION render -o output.mp4 --fps 60. Check lint, snapshots, actual moving video. No API key needed for local procedural graphics; optional media/AI services may cost money.

## GiveMotion — HTML alternative
Upstream: https://github.com/givemotion/givemotion ; https://givemotion.org/
Resolve npm view givemotion version, install that exact version in a separate npm project, read upstream skills/givemotion/SKILL.md and CLI/API documentation. Run its --help and check the actual render/inspect/snapshot interfaces before using them. Compare the same visual brief at identical frame rate and resolution. No claims of an executed render here.

## Three.js / GSAP / postprocessing
https://github.com/mrdoob/three.js ; https://github.com/greensock/GSAP ; https://github.com/pmndrs/postprocessing
The included demo installs three and gsap from exact direct npm versions; Three.js addons supply bloom. Optional pmndrs postprocessing: check npm peer requirements against installed Three version, pin a compatible release and save a lockfile in the isolated project. Do not combine two incompatible postprocessing composers. Set GSAP timeline paused and seek with frame/fps. No real-time animation loops for final output.

## Motion Canvas
https://github.com/motion-canvas/motion-canvas ; https://motioncanvas.io/docs/
In scratch: npm view @motion-canvas/create version; follow the pinned upstream quickstart (npm init @motion-canvas@latest is discovery only, pin resulting versions before CI). Select FFmpeg video exporter during scaffolding or add @motion-canvas/ffmpeg to an existing project and configure the Vite plugin as upstream documents. Run editor with npm start. Native timeline evaluation; inspect the actual export.

## Skia Python
https://github.com/skia-python/skia-python ; https://kyamagu.github.io/skia-python/
In scratch: python -m venv .venv; activate; python -m pip index versions skia-python; install an exact compatible skia-python release, and lock dependencies with pip freeze. Use a Skia Surface, draw each frame at t=frame/fps, export PNG, encode with FFmpeg -framerate 60 -i frame-%06d.png -c:v libx264 -pix_fmt yuv420p out.mp4. No dependency on browser or GPU. Inspect wheel availability on your runner.

## Benchmark before switching defaults
Render the same 3-second original scene (animated UI, glow, internal motion, depth) at 540x960/60. Record actual time, peak memory if measured, output SHA, dropped/duplicated frames, visual review, software/hardware backend. Only rank engines after successful comparable outputs. This repository has not yet benchmarked the optional engines.
