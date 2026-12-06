# ChatGPT — Beyond the Conversation V2

Unofficial concept film, isolated from all existing projects. Actual master was rendered locally, 1920x1080 H.264 / 60 fps / 1,800 frames / 30.000 s / AAC 48 kHz stereo. Full decode passed. Source SHA-256 a06a938522c4c2e68b6b0fe8d03074e377423eba30626f7b398a752651787567; original master SHA-256 1a935a0408f2c239ea897ae646ccb8ec68e072f56c3c99d12814cb7c6df5eda0. The original MP4 and three preview MP4s are delivered in chat, not committed as binary files. CI independently recreates outputs.

## Reproduce
Linux, Python 3.10+, ffmpeg, ffprobe, libcairo, system Inter Display fonts (DejaVu fallback).
```sh
cd production/projects/chatgpt-overhaul-v2
python -m pip install -r requirements.txt
for v in 0 1 2; do python film.py --variant "$v" --width 960 --seconds 3 --out "opening-$v.mp4"; done
python film.py --out final.mp4
ffmpeg -v error -xerror -i final.mp4 -f null -
ffprobe -v error -show_streams -show_format final.mp4
sha256sum final.mp4
```
Native frame-time evaluation and original synthesized stereo soundtrack. No Codex or paid service. Asset: OpenAI mark from Simple Icons v13.21.0, https://github.com/simple-icons/simple-icons/blob/13.21.0/icons/openai.svg ; trademark remains its owner's, unofficial creative concept only.

## Handoff / limitations
Source is an offline Python/NumPy/OpenCV/Pillow raster renderer, perspective projected UI and ribbons, analytic approximation of optical rim. No Three.js installation locally because package registry was unreachable. The three opening previews differ in optical treatment but share their camera choreography; selected clean variant 0 for opening, variant 1 for voice. Actual frame samples were inspected, not a full perceptual playback audit. Creative approval has NOT passed: this is not genuine physically based glass/refraction, depth of field, motion blur, or a geometric logo morph. The interface deconstruction and creation sequences remain simplified and require further creative work to reach the user's original reference quality. Preserve the source and use a separate branch for a true Three.js/GLSL upgrade. No automatic publishing. A new GitHub Actions run may differ in exact hash due to fonts and software versions.
