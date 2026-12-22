---
name: tweakpane
description: Add a Tweakpane v4 parameter GUI (sliders, colors, points, easing curve editor, folders/tabs, FPS graph) to a browser-based animation so timing, easing, colors, particle and post-effect values can be tuned live, then freeze the result as a JSON preset that the headless video render loads with the pane hidden. Use when asked to "add sliders/controls", "let me tweak the timing/easing", "tune the look", build a look-dev panel, save/load presets, or when migrating Tweakpane v3 code (addInput/addMonitor) to v4.
---

# Tweakpane: live sliders for motion tuning, frozen into presets

Tweakpane is a compact, dependency-free GUI for binding JS object properties to controls. In
this repo it has one job: **tune by eye, then export the numbers**. The preset JSON is the
contract between the interactive look-dev page and the deterministic render (Playwright +
ffmpeg, Remotion, HyperFrames, three.js).

Current upstream: **tweakpane 4.0.5** (ES module only), **@tweakpane/plugin-essentials 0.2.1**
(peer `tweakpane ^4`). TypeScript types: `@tweakpane/core` (dev dependency).

## Install

```bash
npm install tweakpane @tweakpane/plugin-essentials
npm install -D @tweakpane/core          # types only, for TS projects
```

CDN (no bundler):
```html
<script type="module">
  import { Pane } from 'https://cdn.jsdelivr.net/npm/tweakpane@4.0.5/dist/tweakpane.min.js';
</script>
```

## v3 -> v4 breaking changes (do not mix)

| v3 | v4 |
|---|---|
| global `Tweakpane.Pane` via `<script>` | `import { Pane } from 'tweakpane'` (ESM only) |
| `pane.addInput(obj, 'k')` | `pane.addBinding(obj, 'k')` |
| `pane.addMonitor(obj, 'k')` | `pane.addBinding(obj, 'k', { readonly: true })` |
| monitor event `'update'` | `'change'` |
| `ev.presetKey` | `ev.target.key` |
| `exportPreset()` / `importPreset()` | `exportState()` / `importState()` (full blade tree) |
| `addSeparator()` | `addBlade({ view: 'separator' })` |

Most tutorials online are v3. If you see `addInput`, translate it.

## Minimal working example

```js
import { Pane } from 'tweakpane';
import * as EssentialsPlugin from '@tweakpane/plugin-essentials';

// 1. One plain object holds every tunable value. The renderer reads ONLY this object.
export const PARAMS = {
  durationSec: 4,
  staggerMs: 60,
  overshoot: 1.2,
  ease: [0.22, 1, 0.36, 1],            // cubic-bezier control points
  accent: '#ff5a1f',
  bg: { r: 0.02, g: 0.02, b: 0.04 },   // float color for shaders
  offset: { x: 0, y: 0 },
  bloom: 1.0,
  particleRate: 120,
  seed: 1337,
};

const pane = new Pane({ title: 'Look dev', expanded: true });
pane.registerPlugin(EssentialsPlugin);

const timing = pane.addFolder({ title: 'Timing' });
timing.addBinding(PARAMS, 'durationSec', { min: 1, max: 20, step: 0.5 });
timing.addBinding(PARAMS, 'staggerMs', { min: 0, max: 300, step: 5 });
timing.addBinding(PARAMS, 'overshoot', { min: 1, max: 2, step: 0.01 });
const easeBlade = timing.addBlade({
  view: 'cubicbezier', value: PARAMS.ease, expanded: true, label: 'ease', picker: 'inline',
});
easeBlade.on('change', (ev) => { PARAMS.ease = ev.value.toObject(); });  // CubicBezier -> [x1,y1,x2,y2]

const look = pane.addFolder({ title: 'Look' });
look.addBinding(PARAMS, 'accent');                              // '#rrggbb' string -> color picker
look.addBinding(PARAMS, 'bg', { color: { type: 'float' } });    // 0..1 components
look.addBinding(PARAMS, 'offset', { x: { min: -1, max: 1 }, y: { min: -1, max: 1 } });
look.addBinding(PARAMS, 'bloom', { min: 0, max: 4 });

const fx = pane.addFolder({ title: 'FX', expanded: false });
fx.addBinding(PARAMS, 'particleRate', { min: 0, max: 1000, step: 10 });
fx.addBinding(PARAMS, 'seed', { step: 1 });

pane.on('change', () => scheduleRedraw());   // any binding changed (ev.last is true on release)
```

`addBinding` infers the control from the value type: number (text, or slider when `min` and
`max` are both given), string, boolean (checkbox), `{r,g,b[,a]}` or color strings (color),
`{x,y}` / `{x,y,z}` / `{x,y,z,w}` (point). Lists: `options: { low: 0, high: 100 }`.
Number formatting: `format: (v) => v.toFixed(3)`. Hex ints as colors: `view: 'color'`.

## Key patterns

**Structure**: `pane.addFolder({ title, expanded })`, `pane.addTab({ pages: [{ title: 'Timing' },
{ title: 'Look' }] })` then `tab.pages[0].addBinding(...)`, `pane.addButton({ title })
.on('click', fn)`, `pane.addBlade({ view: 'separator' })`. Any blade: `.hidden`, `.disabled`,
`.dispose()`; folders: `.expanded`, `.title`. Insert at a position with `index`.

**Monitors** (read-only live values): `pane.addBinding(state, 'frame', { readonly: true })`;
`view: 'graph', min, max` for a scrolling graph, `interval` (ms, default 200), `bufferSize`,
`multiline`/`rows` for logs.

**Essentials plugin** (`pane.registerPlugin(EssentialsPlugin)`):
- `view: 'cubicbezier'` blade: easing editor. `ev.value` is a `CubicBezier` with
  `x1,y1,x2,y2`, `.toObject()` and `.y(x)` (evaluate the easing at progress x). Feed the same
  four numbers to CSS `cubic-bezier()`, Remotion `Easing.bezier(x1,y1,x2,y2)`, GSAP
  `CustomEase`, etc.
- Interval binding: a `{min, max}` object with `min/max/step` options -> range slider
  (random ranges such as three.quarks `IntervalValue(min, max)`).
- `view: 'fpsgraph'` blade with `fpsGraph.begin()` / `fpsGraph.end()` around your render.
- `view: 'radiogrid'` (binding) and `view: 'buttongrid'` (blade) for discrete choices.

**Programmatic updates**: Tweakpane does not watch your object. After changing `PARAMS` in code
(loading a preset, scripted animation), call `pane.refresh()`.

**Events**: per binding `.on('change', ev => ev.value / ev.last / ev.target.key)`; global
`pane.on('change', ...)`. Use `ev.last` to do expensive work (re-simulate particles, rebuild
geometry) only on release.

**Bindings from other skills**: bind directly to live objects when convenient
(`pane.addBinding(bloomEffect, 'intensity', {min:0,max:4})` for a postprocessing effect ref, or
particle system fields), but for video keep a plain `PARAMS` object as the single source and
apply it in your frame function, so the preset reproduces everything.

## Presets: export tuned params as JSON

Two formats, both useful:

```js
// A) Flat preset {key: value}: what the renderer loads. Simplest: serialise PARAMS itself.
pane.addButton({ title: 'Export preset JSON' }).on('click', () => {
  const blob = new Blob([JSON.stringify(PARAMS, null, 2)], { type: 'application/json' });
  const a = Object.assign(document.createElement('a'),
    { href: URL.createObjectURL(blob), download: 'preset.json' });
  a.click(); URL.revokeObjectURL(a.href);
});

// B) Full pane state (v4): values plus folder expanded/hidden state, for restoring the GUI.
const state = pane.exportState();        // plain object, JSON-serialisable
pane.importState(state);                 // also works on a folder: folder.importState(...)
```

Flatten a v4 state into a v3-style preset (upstream migration-guide helper):

```js
function stateToPreset(state) {
  if ('children' in state) return state.children.reduce((t, s) => ({ ...t, ...stateToPreset(s) }), {});
  const b = state.binding ?? {};
  return ('key' in b && 'value' in b) ? { [b.key]: b.value } : {};
}
```

Use the `tag` option (`addBinding(obj, 'speed', { tag: 'speed2' })`) when two bindings share a
key. Note blades (like `cubicbezier`) are not bindings, so copy their value into `PARAMS` in
the change handler as above; that is why format A is the one to render from.

Load a preset back: `Object.assign(PARAMS, await (await fetch('preset.json')).json()); pane.refresh();`.
Commit `preset.json` next to the scene; name variants (`preset.hero.json`, `preset.alt.json`)
and render each.

## Deterministic rendering for video export (hide the pane)

The pane is a DOM overlay; it must never reach a frame, and live-tuning must never leak into
the render.

```js
const q = new URLSearchParams(location.search);
const CAPTURE = q.has('capture');                      // e.g. page.goto('/scene?capture&preset=hero')

if (q.get('preset')) Object.assign(PARAMS, await (await fetch(`preset.${q.get('preset')}.json`)).json());

let pane = null;
if (!CAPTURE) {
  pane = new Pane({ title: 'Look dev' });
  // ... bindings ...
}
// If a pane already exists: pane.hidden = true  (or pane.dispose()) before capture starts.

// Frame clock, never requestAnimationFrame/Date.now() in capture mode:
window.renderFrame = (n) => {
  const t = n / FPS;                                   // seconds on the video timeline
  drawScene(t, PARAMS);                                // pure function of (t, PARAMS)
};
```

Rules:
- In capture mode do not construct the pane at all (cleanest), or set `pane.hidden = true`
  before frame 0. If you capture with `page.screenshot`, also hide any other overlay; if you
  capture the canvas (`canvas.toDataURL`, `preserveDrawingBuffer: true`), DOM overlays are
  excluded anyway, but still disable the pane so its change handlers cannot fire.
- `PARAMS.seed` feeds every PRNG (three.quarks `Math.random` override, noise seeds), so a
  preset fully reproduces a shot.
- Do not keep the `fpsgraph` or monitor blades running in capture: they poll on intervals.
- Easing from the bezier blade must be evaluated per frame from `t` (e.g. `bezier.y(progress)`
  or your animation library's bezier function), never by CSS transitions running in real time.
- Frames -> video: `ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 out.mp4`.

**Remotion**: tune in a plain Vite page or in Remotion Studio (render the pane only when
`getRemotionEnvironment().isStudio`, if that API is available in your Remotion version), export
the JSON, then pass it as composition `defaultProps`/`--props=preset.json` so CLI/Lambda renders
never touch Tweakpane. Remotion Studio also has its own props editor via a zod `schema`.

## Pitfalls

- Mixing v3 snippets (`addInput`, `addMonitor`, `exportPreset`) with v4 throws `not a function`.
- `min`/`max` without both -> text field, not slider. `step` also quantises loaded preset values.
- Point/color objects are bound by reference: replacing `PARAMS.offset = {...}` breaks the
  binding; mutate fields or call `pane.refresh()` after `Object.assign` on the parent.
- Heavy handlers on every `change` while dragging stall the preview: gate on `ev.last`.
- React: create the pane in `useEffect`, `pane.dispose()` in cleanup (StrictMode mounts twice).
- Keep `PARAMS` JSON-serialisable (no three.js objects) so presets round-trip.

## Hands off to

- `video-studio:three-quarks` - bind emission rate, sizes, forces, colors; `seed` for replay.
- `video-studio:react-postprocessing` - bind bloom/DOF/grain/vignette values during look-dev.
- `video-studio:librosa` - expose beat offset / sensitivity sliders while syncing.
- `video-studio:ffmpeg` - encode the captured frames; `video-studio:effectcraft` - compositing.
- `video-studio:manim`, `video-studio:whisperx`, `video-studio:openverse`, `video-studio:video-studio` (router).
- Plugins: `remotion` (feed presets as props), `hyperframes` (HTML-to-video; same `?capture`
  pattern), `webgpu-threejs-tsl` (bind TSL `uniform()` values), `shader-skills` (shader uniforms).

Source & license: [cocopon/tweakpane](https://github.com/cocopon/tweakpane), MIT License; essentials plugin [tweakpane/plugin-essentials](https://github.com/tweakpane/plugin-essentials), MIT. Docs: https://tweakpane.github.io/docs/ . Verified against tweakpane 4.0.5 / plugin-essentials 0.2.1.
