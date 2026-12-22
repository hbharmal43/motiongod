---
name: effectcraft
description: Drive EffectCraft, an open-source After Effects-style motion graphics and compositing app written in pure Rust, headlessly through its CLI, MCP server or scripting - compositions, text/shape/solid layers, keyframes, expressions, 308 effects, 3D cameras and lights, Essential Graphics templates, Lottie export and a render queue (H.264, ProRes 4444, WebM alpha, EXR). Use when the user wants After Effects-like compositing or titles without Adobe, a native (non-browser) motion-graphics render, to composite renders with effects/glow/keying/tracking, to batch-render a lower-third template, or mentions EffectCraft, `.ecproj` or `effectcraft-cli`.
---

# effectcraft: After Effects-style compositing from the command line

EffectCraft (by the ArtCraft team) rebuilds the After Effects model in Rust: projects of **compositions**, made of **layers** (solid, shape, text, footage, precomp, null, adjustment, camera, light), whose **properties** are animated with **keyframes** or JavaScript **expressions**, with **effects** stacked per layer, rendered by a **render queue**. It encodes video itself (no FFmpeg inside). Everything a user can do is an engine **command** with a stable id and JSON params, which is what makes it agent-friendly.

**Status: alpha.** First commit 1 Oct 2026, latest release v0.27.0 (20 Dec 2026), releases every few days. Upstream says it is not yet recommended for production client work; macOS is the most tested platform. Always look at a rendered frame before trusting output, and check `list_commands` / `describe_command` rather than assuming a param from memory: commands change between releases.

Upstream: https://github.com/storytold/effectcraft. Agent guide: `docs/agents.md`. Command and MCP detail for this skill: [references/commands.md](references/commands.md).

## When to pick it (vs siblings)

- Pick **effectcraft** for layer-based compositing, AE-style titles and lower thirds, keying, tracking, Lottie output, or a native render with no browser.
- Pick **manim** for math/diagram explainers, a browser engine (Remotion/HyperFrames) for web-UI-style motion, **ffmpeg** alone for simple encode/overlay/concat jobs.

## Install

Prebuilt (recommended): https://github.com/storytold/effectcraft/releases/latest (or https://getartcraft.com/apps/effectcraft).

| OS | Package | Where `effectcraft-cli` ends up |
|---|---|---|
| Windows | `effectcraft-<ver>-windows-x64.msi` (also arm64/x86, portable zips) | `%LOCALAPPDATA%\Programs\ArtCraft\EffectCraft\effectcraft-cli.exe` (not on PATH) |
| macOS | `effectcraft-<ver>-macos-universal.dmg` for the app; the CLI is the separate `effectcraft-cli-<ver>-macos-universal.zip` | wherever you unzip it |
| Linux | AppImage, Flatpak, `.deb`, `.rpm`, tar.gz (x86_64, aarch64) | `/usr/bin/effectcraft-cli` for deb/rpm |

Silent Windows install: `msiexec /i effectcraft-<ver>-windows-x64.msi /qn`.

From source (Rust 1.95+):

```bash
git clone https://github.com/storytold/effectcraft && cd effectcraft
cargo build --release -p effectcraft-cli         # target/release/effectcraft-cli
cargo run --release -p effectcraft -- --demo     # the desktop app with the demo project
```

Check: `effectcraft-cli --version` and `effectcraft-cli info --json`.

### Register the MCP server (best interface for an agent)

```bash
# Windows (PowerShell), default install
claude mcp add effectcraft -- "$env:LOCALAPPDATA\Programs\ArtCraft\EffectCraft\effectcraft-cli.exe" mcp --autosave
# Linux / macOS with the CLI on PATH
claude mcp add effectcraft -- effectcraft-cli mcp --autosave
```

- Headless `mcp`: no window, CPU render (add `--gpu` for the GPU compositor). `--project file.ecproj` or `--demo` to start with content.
- `--autosave`: checkpoints after every edit so a server restart does not lose work. Without it, headless work exists only in memory until `save_project`.
- Bridge mode: run the app with `effectcraft --control 9877`, register `effectcraft-cli mcp --bridge 9877`, and every change shows live; adds `screenshot` and `ui_*` tools.

## Three ways in

| Interface | Use for |
|---|---|
| **MCP** tools (`execute_command`, `add_keyframe`, `set_property`, `add_effect`, `render_frame`, `batch`, `run_script`...) | interactive building, looking at frames as you go |
| **CLI** `effectcraft-cli exec / run / set / get / props / render-frame / render / script` | one-shot scripting, CI, batch renders; `--json` for machine output |
| **Scripting** `effectcraft-cli script build.jsx` or MCP `run_script` | After Effects ExtendScript-style object model (`app.project.items.addComp(...)`, `comp.layers.addText(...)`, `setValueAtTime`) |

## Minimal working example (CLI only)

```bash
# 1. New project with a 1080p30 5-second comp
effectcraft-cli exec comp.new '{"name":"Main","width":1920,"height":1080,"frameRate":30,"duration":5,"background":"#101014"}' \
  --empty --save-as main.ecproj

# 2. Add layers and animate, in one run (each step is "<command-id> <json>")
effectcraft-cli run main.ecproj \
  layer.newShape '{"kind":"ellipse","name":"Ring","size":[400,400],"fill":"#e0368f","position":[960,540]}' \
  layer.newText  '{"text":"Hello","name":"Title","size":160,"fill":"#ffffff","position":[960,560]}' \
  prop.addKey '{"layer":"Title","path":"transform/opacity","time":0,"value":0}' \
  prop.addKey '{"layer":"Title","path":"transform/opacity","time":0.8,"value":100}' \
  --save

# 3. Easing and an effect
effectcraft-cli set Main Ring transform/rotation --expression 'time*90' main.ecproj --save
effectcraft-cli exec effect.apply '{"layer":"Ring","effect":"Glow"}' main.ecproj --save

# 4. Look at a frame, then render
effectcraft-cli render-frame main.ecproj --comp Main --time 1 --max-side 640 --out check.png
effectcraft-cli render main.ecproj --comp Main --out main.mp4 --progress
```

Same thing over MCP:

```text
execute_command {"command":"comp.new","params":{"name":"Intro","width":1920,"height":1080,"frameRate":30,"duration":4}}
execute_command {"command":"layer.newText","params":{"text":"Hello","name":"Title","size":160,"fill":"#ffffff"}}
add_keyframe {"layer":"Title","path":"transform/position","keys":[{"time":0,"value":[-300,540]},{"time":1.5,"value":[960,540]}],"interpolation":"easyEase"}
add_effect {"layer":"Title","effect":"Glow","values":{"threshold":40,"radius":30}}
render_frame {"time":1.0,"max_side":640}
save_project {"path":"intro.ecproj"}
```

## The patterns that matter

1. **Orient first**: `get_state` -> `get_project` -> `get_comp {}`. CLI: `effectcraft-cli info --json`, `effectcraft-cli props Main '#1' main.ecproj`.
2. **Discover, don't guess**: `list_commands {"filter":"mask"}` then `describe_command {"command":"mask.new"}` (params + JSON Schema). CLI: `effectcraft-cli exec --list --schemas --json`. Unknown param keys are rejected with the accepted list - read the error.
3. **Name layers at creation** (`name` on `layer.newText/newShape/newSolid/newNull/newCamera/newLight`) so later calls can say `"layer":"Title"`. Layers can also be referenced by id or `"#n"` (1-based from the top).
4. **Property paths** come from `get_layer {"layer":"Title","flat":true}`: `transform/position`, `transform/scale`, `transform/opacity`, `transform/rotation`, `effects/#1/blurriness`, `contents/.../gfill/colors`, or `@uid`.
5. **Keyframes**: `add_keyframe` with `keys:[{time,value}...]` and `interpolation: linear|bezier|hold|easyEase`. Fine-tune easing with `keys.select` + `keys.velocity {"outSpeed":0,"outInfluence":33.33}`.
6. **Expressions**: `set_property {"layer":2,"path":"transform/rotation","expression":"time*90"}`. JavaScript with `wiggle`, `loopOut`, `thisComp.layer("...")`. Replies carry `evaluated` and `expressionError` - check them.
7. **Effects**: `list_effects {"filter":"glow"}` -> `add_effect {layer, effect, values}` (one undo step) -> tweak with `set_property` on the returned `effects/#n/...` paths. 308 effects: blur, color correction (Curves, Levels...), distort, generate (Fractal Noise, Gradient Ramp, Audio Spectrum...), keying (Keylight), simulation (particles, Shatter...), stylize (Glow...), time (Echo, Posterize Time), transitions; plus layer styles.
8. **Atomic multi-step edits**: `batch {"steps":[...]}` - one undo step, rolls back on failure, `"$1.layer"` references an earlier step's result. CLI equivalent: `run` with several pairs, or `run --commands steps.json` (JSON array or JSON Lines) for long builds.
9. **Shapes**: `layer.newShape {kind: rect|rounded|ellipse|star|polygon|none, size, fill, stroke, strokeWidth, position}`, then `layer.addShapeItem {layer, kind:"trim"}` etc. (returns the item `path` to animate, e.g. trim `end` for write-on lines).
10. **Text**: `layer.newText {text, font, style, size, fill, position | box, justify, tracking, ...}`; restyle ranges with `layer.setText {"range":[6,11],"fill":"#ff5500"}`. Fonts: `list_fonts {"query":"inter"}`; add a font folder with env `EFFECTCRAFT_FONT_DIRS`.
11. **Footage and sequences**: `file.import {"paths":["/renders/shot_0001.png"],"sequence":true,"frameRate":30}` imports a numbered run as one item; then `layer.addItem {"item":"..."}`. Interpret with `file.interpretFootage`.
12. **Layer timing**: `layer.timing {"layers":["Scene 2"],"start":5.1}` moves a layer in comp seconds. Precomps for scenes: build each scene as a comp, then add it as a layer of the master.
13. **3D**: 3D layers, one/two-node cameras with depth of field, parallel/spot/point/ambient/environment lights, soft shadows (`layer.newCamera`, `layer.newLight`).
14. **Keying, tracking, roto**: Keylight + `effect.pickColor`; `track.motion` / `track.analyze {"wait":true}` / `track.apply`; Warp Stabilizer; 3D Camera Tracker; Roto Brush (`roto.stroke`, `roto.propagate {"wait":true}`). Always pass `"wait": true` headless.
15. **Templates (lower thirds at scale)**: build a comp, expose controls to Essential Graphics, `essential.exportTemplate {"comp":"Lower Third","path":"lt.ectemplate"}`, then batch-render variants:
    `effectcraft-cli render --template lt.ectemplate --values values.json --out 'name_[#####].png'` with `values.json` like `{"Title":"Jane Doe","Bar Color":"#00c080"}`.
16. **Lottie**: `effectcraft-cli exec file.exportLottie '{"comp":"Main","path":"main.json"}' main.ecproj --json` (or `.lottie`). The reply's `warnings` list everything Lottie cannot express (most effects, cameras, lights, footage). Import: `file.importLottie`.
17. **AE-style scripts**: `effectcraft-cli script build.jsx --save-as main.ecproj`. Wrap in `app.beginUndoGroup()/endUndoGroup()`; call engine commands from scripts with `app.run(id, params)`. Scripts cannot write files or use the network unless the user enables it in Preferences.
18. **Check visually**: `render_frame {"times":[0,0.5,1,2,3],"max_side":320}` returns one contact-sheet PNG - the fastest way to review motion.

## Render and export

```bash
effectcraft-cli render main.ecproj --comp Main --out main.mp4                       # H.264 (format from extension)
effectcraft-cli render main.ecproj --comp Main --out main.mov --format prores --prores 4444 --channels rgba   # alpha master
effectcraft-cli render main.ecproj --comp Main --out main.webm --channels rgba     # VP9 with alpha + Opus
effectcraft-cli render main.ecproj --comp Main --out 'frames/main_[#####].png' --channels rgba   # PNG sequence
effectcraft-cli render main.ecproj --comp Main --out 'main_[#####].exr' --exr-compression piz --exr-depth half
effectcraft-cli render main.ecproj --comp Main --out draft.mp4 --resolution half --quality draft --start 0 --end 2
```

Formats: `h264 hevc av1 prores webm png jpeg tiff exr tga gif wav aiff`. Other options: `--fps N`, `--work-area`, `--bitrate KBPS`, `--audio auto|on|off`, `--profile main|main10` and `--rate-control`/`--video-quality`/`--keyint` (HEVC/AV1), `--webm-codec vp9|av1`, `--audio-bitrate`, `--progress` (machine-readable progress on stderr). Frame-number placeholder in paths: `[#####]`. Single frames: `render-frame --time S | --frame N [--transparent] --out f.png`.

From the queue instead (MCP or bridge): `renderQueue.add {comp, format, channels:"rgba", proresProfile:"4444", output}` then `renderQueue.render {"wait":true}`.

For delivery encodes (yuv420p H.264 with faststart, loudnorm, burned captions, platform reframes), render a ProRes or PNG master here and finish in `ffmpeg`.

## Common pitfalls

- **`render` / `exec` without a project opens the demo project.** Always pass `main.ecproj` (or `--project`), or `--empty` when creating.
- **`comp.new` defaults**: omit params and you get 1920x1080, **29.97 fps**, 10 s. Always set `frameRate` and `duration`.
- **Edits not saved**: CLI edits need `--save` / `--save-as`; headless MCP needs `save_project` (or `mcp --autosave`).
- **Layer time vs comp time**: `add_keyframe` / `set_property` with `time` use **layer** time; `get_property` and `render_frame` use comp time. On offset layers pass `"timeBase":"comp"`.
- **Shell quoting**: params are JSON. In PowerShell wrap JSON in single quotes and keep inner double quotes; in cmd.exe it gets painful - use `run --commands steps.json` instead.
- **Long command lines** (Windows caps at 32 767 chars): use `run --args-file` or `run --commands FILE|-`.
- **Background jobs**: tracking, roto, warp stabilizer and renders run in the background in the app; pass `"wait": true` in headless/CLI use.
- **Outputs never overwrite sources**: a render path that hits footage, a proxy or the project file is refused. Two queue items writing the same file refuses the whole render.
- **Fidelity**: alpha software. Verify frames (`render_frame`, contact sheets) and check effect output, text shaping and 3D intersections before delivering. Report regressions upstream.
- **Missing footage after opening**: `execute_command footage.check {"wait":true}` then `file.findMissing`; `render --allow-missing` to render anyway.
- **Linux Wayland drag-and-drop** does not work in the app; use File > Import or `file.import` (irrelevant headless).

## Hands off to

- `ffmpeg` - final delivery encodes from the ProRes/PNG master, loudness normalization to -14 LUFS, burned captions, 9:16 / 1:1 / 16:9 versions, GIFs.
- `manim` - generate math/diagram plates (render with `-t` for alpha), then composite them here.
- `whisperx` - word timings for captions or for keyframing text on spoken words.
- `librosa` - beat times to place keyframes and cuts on the music.
- `openverse` - CC-licensed music and SFX to import as audio layers.
- `three-quarks`, `react-postprocessing`, `tweakpane` - browser/WebGL particle and post-processing work; render to image sequences and import here to composite.
- `video-studio` - the router that decides which engine owns each stage.

Source & license: EffectCraft, https://github.com/storytold/effectcraft (dual-licensed MIT OR Apache-2.0; GitHub lists Apache-2.0). ArtCraft name and logos are trademarks and not covered by that license. This skill is an independent usage guide.
