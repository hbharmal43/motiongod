---
name: mg-styles
description: Index of 15 proven motion-design styles (frame-by-frame line boil, isometric 2.5D, flat vector, line art, 3D render, shape morph, sticker explainer, cyberpunk HUD, collage, aurora glass, Bauhaus, synthwave/VHS, pixel art, liquid motion, variety captions), each with a complete one-shot prompt, review rubric, render harness and code-synthesised soundtrack. Use when the user wants a specific motion-graphics look, asks "what style should this be", or wants a 10-second style film from one prompt.
---

# mg-styles: 15 motion styles, one prompt each

Upstream: [Vincentwei1021/mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) (MIT). Every film was made by an AI writing code, with no image or video generation. The picture is SVG/Canvas/WebGL/Three.js (Blender for the 3D film). The soundtrack is synthesised by `audio.py`.

Watch them all: https://vincentwei1021.github.io/mg-styles-15/

## Where the files are

If this repo was cloned with submodules, everything is local at `vendor/mg-styles-15/`. Otherwise read from GitHub:
`https://raw.githubusercontent.com/Vincentwei1021/mg-styles-15/main/<path>`

| File | Purpose |
|---|---|
| `prompts/<id>.md` | The full prompt for that style. Send the whole block. |
| `template.md` | Four-section template for writing a NEW style (output spec, technical route, creative seed, signature features) |
| `rubric.md` | Review rubric. Have a second pass score the render and revise twice. |
| `harness/render.mjs` | Headless-Chrome frame renderer for pages that expose `window.renderAt(t)` |
| `lib/audio/` (`mgaudio`) | Python music/SFX synth with recipes (chill, club, fun, retro, world) and 103 instrument samples |
| `demos/<id>/` | Full source of each finished film (`index.html`, `cues.json`, `audio.py`) |

## The styles

| # | Style | id | Best for |
|---|---|---|---|
| 01 | Frame-by-Frame / Line Boil | `05-cel-boil` | Handmade warmth, indie brands |
| 02 | Isometric 2.5D | `03-isometric` | Systems, cities, product ecosystems |
| 03 | Flat Vector | `01-flat-vector` | SaaS explainers, friendly brands |
| 04 | Line Art | `02-line-art` | Elegant, minimal, one-line reveals |
| 05 | 3D Render (C4D/Blender look) | `04-3d-render` | Premium product, soft 3D type |
| 06 | Shape Morph | `08-morph` | Logo stings, transitions between ideas |
| 07 | Sticker Explainer | `19-paperclip` | Educational, playful facts |
| 08 | Cyberpunk HUD / FUI | `22-hud` | Tech, security, data, games |
| 09 | Collage / Cut-out | `06-collage` | Editorial, culture, magazine |
| 10 | Aurora & Glassmorphism | `12-aurora-glass` | AI products, modern apps |
| 11 | Geometric Bauhaus | `09-bauhaus` | Beat-driven typography, design brands |
| 12 | 80s Synthwave / VHS | `10-synthwave` | Retro, music, nostalgia |
| 13 | Pixel Art | `20-pixel` | Games, playful tech (pair with `pixelfx`) |
| 14 | Liquid Motion | `07-liquid` | Beverages, beauty, fluid brands |
| 15 | Variety Captions (9:16) | `18-hanazi` | Vertical social, reaction/variety edits |

## How to use

1. Pick a style with the user. Show them the gallery link and the table above.
2. Read `prompts/<id>.md`. Keep **Signature features** as-is, because they make the style recognisable. Replace **Creative seed** (story, brand, copy, colours) with the user's. Edit **Output** for aspect and length (e.g. 1080×1920, 15 s).
3. Build the page so it draws any moment via `window.renderAt(t)`. Render with `harness/render.mjs`, or port the look into HyperFrames/Remotion if the project uses one.
4. Soundtrack: `audio.py` with `mgaudio` on the same `cues.json`. Or use `openverse` / `elevenlabs:music`, then `librosa` to get the cues.
5. Mux with `ffmpeg`, then review with `rubric.md` and revise (the originals went through two rounds).

Needs Node, Chrome and ffmpeg (Blender for style 05).

## Hands off to
`video-studio` (pipeline) · `motion-design` / `motionmaxxing` (craft) · `librosa` (cues from music) · `ffmpeg` (export) · `pixelfx` (style 13) · `blender-agent-skills` (style 05)

Source & license: Vincentwei1021/mg-styles-15, MIT. This file is an index; the prompts and code remain upstream.
