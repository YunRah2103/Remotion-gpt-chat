# ASCII video conversion toolkit — agent start here

Standalone, opt-in toolkit. Do not modify existing Remotion compositions, YUNEX worker, other production pipelines or approved footage. Source pins are in [tools.lock.json](tools.lock.json). Original upstream licenses remain in each archive. This is not a finished film.

## Acquire the tools
From repo root on Linux, Python 3.11+ and git:
```bash
python production/toolkits/ascii-video/fetch_tools.py --out /tmp/ascii-tools
# Or just the recommended engine:
python production/toolkits/ascii-video/fetch_tools.py --tool ascii-render --out /tmp/ascii-primary
```
The downloader checks each exact commit, exports an archive and source directory, and writes SHA-256 hashes. It does not execute upstream code. Use a new output directory for every download. The GitHub Actions workflow "ASCII video toolkit — pinned downloads" makes the licensed source archives available as an artifact. Rerun when it expires. No dependencies are installed into the Remotion project.

| Tool | Purpose | Licence |
|---|---|---|
| ASCII Render | First choice: colored glyphs, edge detection, glow, glitch, music-reactive effects, MCP preview and render | MIT |
| Glyph | Native Zig comparison engine; use standalone executable, keep GPL source and notices with redistribution | GPL-2.0 text in LICENSE |
| ASCIIDEIA | CPU Python fallback, full color, chars mode, MP4/audio | MIT |
| Vidcii | Lightweight OpenCV reference, HD/custom glyph settings | MIT |
| Wodlie/ascii-video | Candidate only; no LICENSE found at pinned commit | Blocked pending licence/permission |

## Preferred agent workflow: ASCII Render
Install Node 20+ (prefer supported newer LTS), ffmpeg/ffprobe and fonts-dejavu-core. Inspect upstream package scripts and lockfile before installing. Work in the downloaded engine, not the Remotion root:
```bash
cd /tmp/ascii-tools/ascii-render
npm ci
npm run build:mcp
npm run mcp:test -- /absolute/path/to/approved-clip.mp4 /tmp/ascii-review
```
If npm ci fails because no lockfile is supplied, inspect upstream instructions and use npm install only in that isolated checkout. This upstream smoke command is documented, not yet proven in our repository. Configure a stdio MCP client, if your environment allows it, with command node and argument /tmp/ascii-tools/ascii-render/mcp/dist/server.mjs. No credentials required. Do not assume the ChatGPT GitHub connector itself can execute MCP. In a shell-enabled agent, consult the upstream mcp/smoke-test.mjs for direct SDK client usage.

Call video_info, list_styles, preview_frame, then render_video. Read the actual tool schemas, do not invent parameter names. Compare stills and a moving 5-second preview before committing to a full render. Keep actual glyphs, not a raster filter masquerading as ASCII. Use original or licensed footage only. Never download/reuse unapproved source URLs automatically.

## Alternatives
- Glyph: inspect pinned readme.md/build.zig and Zig version requirements; use zig build -Doptimize=ReleaseFast (FFmpeg support must stay enabled). Example: glyph -i input.mp4 -o output.mp4 -c -e --keep_audio --codec libx264. Do not assume Linux build success.
- ASCIIDEIA: isolated Python virtualenv, pip install -r requirements.txt, then python asciideia.py video /absolute/clip.mp4 color colored algo chars render /absolute/out/ render_mode retro.
- Vidcii: isolated Python virtualenv, pip install -r requirements.txt, then python vidcii.py /absolute/clip.mp4 --export /absolute/out.mp4 --export-preset hd --color. Inspect actual output dimensions, FPS and audio.
- Wodlie: link/pin for research only; obtain a verified reuse licence before downloading for production or redistributing. Do not vendor its code.

## SPECTRAL visual brief
2D, dark OLED-black realistic coding IDE, slightly tilted perspective, floating desktop simulation window, readable syntax-highlighted code, restrained glitch, cyan/white/amber accents, recognizable detailed moving eye, brain or jaguar. Aim for 156 x 58 = 9,048 glyph cells in the display where supported. Verify actual grid and keep glyph edges sharp; do not claim exact count if the engine cannot deliver it. Avoid overly geometric subjects, washed-out background and static pan-only motion. Compare engines on identical input. The approved visual previews establish direction; they are not a video asset or proof of a completed render.

## Remotion composition and QA
Keep the converter output as an intermediate video. Place it under the project public media folder only if the footage licence allows it; otherwise use a temporary local working directory. Build a separate 2D composition, not a replacement for Root.tsx compositions; use Remotion OffthreadVideo/staticFile or an equivalent FFmpeg compositor, preserving source motion and audio. Render portrait 1080x1920, 60 fps with actual 60 fps source/animation if available; never describe duplicated 30 fps as native 60. H.264 yuv420p, AAC stereo, use high quality encoding (35–50 Mbps if appropriate). Target 30–40 s unless the brief says otherwise. Original audio only when requested. No watermark.

Before handoff: ffprobe streams/resolution/fps/duration; full decode (ffmpeg -v error -i final.mp4 -f null -); inspect actual moving previews and glyph close-ups, verify audio, compute SHA-256. Save exact source pins, commands, input rights, output hash and artifact run ID. Do not report install, smoke or render as passed without evidence.

## Agent handoff
Report selected engine, actual setup status, visual comparison, source file and rights, exact output paths, workflow run and artifact IDs, remaining issues. Reuse successful downloads/renders, no duplicate work, no paid services. Source download is not runtime validation.
