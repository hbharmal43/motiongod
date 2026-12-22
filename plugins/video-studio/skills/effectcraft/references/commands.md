# EffectCraft command and tool reference (for agents)

Condensed from upstream `docs/agents.md`, `apps/effectcraft-cli/src/main.rs` and the engine command specs (release v0.27.0, Dec 2026). EffectCraft changes fast: confirm any command with `describe_command` (MCP) or `effectcraft-cli exec --list --schemas --json` before relying on a param.

## CLI subcommands

```
effectcraft-cli <info|commands|exec|run|props|get|set|render-frame|render|script|replay|mcp> [args] [--json]
  info                                     project + engine summary
  commands [--filter TEXT] [--enabled]     list engine commands
  exec <command-id> [--params JSON]        run one engine command (exec --list: list them)
  run <id> <json> [<id> <json> ...]        run several commands in order
  run --args-file F                        one argument per line (no command-line length limit)
  run --commands FILE|-                    JSON array of {"command": ID, "params": {...}} or JSON Lines
  props <comp> <layer> [--flat] [--time S] property tree with paths
  get <comp> <layer> <path> [--time S]
  set <comp> <layer> <path> <value> [--time S] [--expression E]
  render-frame [--comp C] [--time S | --frame N] [--max-side PX | --scale K] [--out F.png] [--transparent]
  render [--comp C] --out FILE [--format F] [--start S] [--end S] [--work-area] [--fps N] ... | --queue
  render/render-frame --template T.ectemplate [--values V.json]
  script FILE.jsx [F.ecproj] | --eval CODE
  replay SCRIPT.jsonl [--keep-going]
  mcp [--autosave | --bridge PORT] [--automation-read-root DIR] [--automation-write-root DIR]
options: --project F.ecproj | --demo | --empty   --save | --save-as F   --bridge PORT   --json   --gpu
<comp>: id or name, '-' = active comp; <layer>: id, '#n' or name; <value>: JSON or bare string
```

Errors print `{"error": ...}` and exit 1; usage errors exit 2. `--save` runs on the same project take an OS lock and queue behind each other.

`mcp --automation-read-root / --automation-write-root` confines the agent's file access (scripts are then refused) - useful in sandboxes.

## MCP tools

| Tool | Purpose |
|---|---|
| `list_commands {filter?, enabled_only?, schemas?, compact?}` | discover command ids and params |
| `describe_command {command}` | one command: label, menu, shortcut, params doc, JSON schema, enabled/why |
| `execute_command {command, params?}` | run any engine command (undoable) |
| `get_state` | active comp, time, selection, app version, export formats |
| `get_project` / `get_comp {comp?}` | items, comp settings, layers |
| `get_layer {layer, comp?, time?, depth?, flat?}` | property tree with `path`s |
| `get_property {layer, path, comp?, time?}` | value, keys, expression, enum `options` |
| `set_property {layer, path, value?, time?, timeBase?, expression?, comp?}` | static value, keyframe (with time) or expression |
| `add_keyframe {layer, path, time+value \| keys:[...], timeBase?, interpolation?}` | `linear|bezier|hold|easyEase` |
| `list_effects {filter?, compact?}` / `add_effect {layer, effect, values?}` | effects catalogue / apply with values in one undo step |
| `list_fonts {query?, variable?, rescan?}` | fonts usable by text layers |
| `render_frame {comp?, time? \| times?, columns?, labels?, max_side?, path?, transparent?}` | PNG frame or contact sheet (1-64 times) |
| `open_project {path \| demo \| new}` / `save_project {path?}` | files |
| `undo` / `redo` / `history {goto?}` | branching history |
| `batch {steps:[{command, params}], label?, atomic?}` | many commands, one undo step, `"$N.key"` result references |
| `run_script {code, name?}` | AE-style JavaScript object model |
| `script_ui {...}` | drive ScriptUI windows opened by scripts |
| bridge only: `screenshot`, `ui_inspect`, `ui_elements`, `ui_click`, `ui_drag`, `ui_key`, `ui_type`, `ui_set`, `control` | operate the live app window |

## Frequently used engine commands (params as documented upstream)

| Command | Params (abridged) |
|---|---|
| `comp.new` | `{name?, width?, height?, frameRate?, duration? (s), startTime?, background? [r,g,b]\|#hex, pixelAspect?, shutterAngle?, motionBlurSamples?, renderer?: classic3D\|advanced3D, open?}` (defaults 1920x1080, 29.97 fps, 10 s) |
| `comp.open` / `comp.settings` / `comp.info` | `{comp}` ... |
| `layer.newSolid` | `{name?, color? #hex\|[r,g,b], width?, height?, pixelAspect?}` |
| `layer.newShape` | `{kind?: rect\|rounded\|ellipse\|star\|polygon\|none, name?, size?, fill?, fillOpacity?, stroke?, strokeWidth?, strokeOpacity?, position?}` |
| `layer.newText` | `{text?, name?, position? [x,y] \| box? [x,y,w,h], font?, style?, size?, fill?, stroke?, strokeWidth?, tracking?, leading?, justify?, allCaps?, ...}` |
| `layer.newNull` / `layer.newAdjustment` | `{name?}` |
| `layer.newCamera` / `layer.newLight` | `{name?, ...}`; light `kind` includes `Environment` |
| `layer.addItem` | `{item}` - put a footage item or comp into the active comp |
| `layer.addShapeItem` | `{layer, kind, group?}` - returns `{uid, path}` (e.g. trim paths) |
| `layer.setText` | `{layer, range?: [start,end], ...character/paragraph attributes}` |
| `layer.timing` | `{layers, start?, in?, out?, delta?, inDelta?, outDelta?}` (comp seconds) |
| `layer.arrange` | `{layers, above? \| to: front\|forward\|backward\|back \| index}` |
| `layer.setParent` / `layer.setTrackMatte` | `{layers, parent}` / `{layers, matte, kind}` |
| `layer.addMask` / `layer.mask.set` | `{layer, shape: rect\|ellipse\|rounded, rect, roundness}` / `{field: feather\|expansion\|opacity, value}` |
| `prop.set` / `prop.addKey` / `prop.get` | `{layer, path, value?, time?, timeBase?: layer\|comp}` |
| `keys.select` / `keys.velocity` | select keys by `{layer, path, time}`; then `{outSpeed, outInfluence, ...}` |
| `effect.apply` | `{layer, effect}` -> `{effects:[uid], paths:["effects/#n"]}` |
| `effect.pickColor` | `{layer, effect, param, x, y, average?}` (keying) |
| `file.import` | `{paths:[...], sequence?, frameRate?, alphabetical?}` |
| `file.interpretFootage` | `{items:[id], frameRate?, startTimecode?, preserveRgb?}` |
| `file.exportLottie` / `file.importLottie` | `{comp, path, includeExpressions?}` / `{path}` |
| `file.importAep` / `file.exportAep` | After Effects project interchange with loss reports (`dryRun`, `allowLosses`) |
| `file.importTimeline` / `file.exportTimeline` | FCP7 XML / FCPXML / OTIO / EDL / AAF / OMF |
| `essential.set` / `essential.exportTemplate` / `essential.importTemplate` | Essential Graphics controls and `.ectemplate` files |
| `renderQueue.add` | `{comp?, comps?, format?: h264\|hevc\|av1\|prores\|uncompressed\|webm\|png\|jpeg\|tiff\|exr\|tga\|gif\|wav\|aiff, output?, quality?, resolution?, timeSpan?: workArea\|comp\|custom, start?, end?, frameRate?, channels?: rgb\|rgba\|alpha, bitrate?, proresProfile?, exrCompression?, exrBitDepth?, audio?: auto\|on\|off, loop?, ...}` |
| `renderQueue.render` | `{wait?: bool}` |
| `track.motion` / `track.setPoint` / `track.analyze` / `track.apply` | point tracking (`"wait": true` headless) |
| `track.warpStabilizer` / `warp.analyze` | stabilization |
| `track.camera` / `camera.createFromSolve` | 3D camera tracking |
| `roto.stroke` / `roto.propagate` / `roto.freeze` | Roto Brush |
| `journal.export` | the session's commands as a replayable `.jsonl` |

## Scripting (After Effects-style)

```js
app.beginUndoGroup("Build");
var comp = app.project.items.addComp("Lower Third", 1920, 1080, 1, 5, 30);   // name, w, h, pixelAspect, duration, fps
var bar  = comp.layers.addSolid([1, 1, 1], "Bar", 1920, 120, 1, 5);
bar.property("ADBE Transform Group").property("ADBE Position").setValue([960, 960]);
var t = comp.layers.addText("Jane Doe");
t.name = "Name";
var pos = t.property("ADBE Transform Group").property("ADBE Position");
pos.setValueAtTime(0, [-400, 900]);
pos.setValueAtTime(0.6, [300, 900]);
app.run("layer.newShape", {kind: "ellipse", name: "Dot"});    // any engine command
app.endUndoGroup();
```

Run with `effectcraft-cli script build.jsx --save-as lt.ecproj` or MCP `run_script {code}`. Script times (`setValueAtTime`) are comp time.

## Repro / regression scripts

`journal.export {path}` writes the session's commands as JSON Lines; `effectcraft-cli replay file.jsonl [--json] [--keep-going]` replays them headless. Lines can assert results:
`{"expect": {"query": "comp.info", "pointer": "/frameRate", "equals": 30}}`. Useful to make an agent-built project reproducible.
