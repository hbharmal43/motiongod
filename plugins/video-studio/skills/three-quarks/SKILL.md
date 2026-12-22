---
name: three-quarks
description: Build particle systems and VFX (fire, smoke, sparks, magic, explosions, trails, dust, confetti, muzzle flashes) for three.js scenes with three.quarks, including the quarks.r3f React Three Fiber bindings and the WebGPU batch renderer, and render them deterministically frame-by-frame for video export. Use when a 3D or motion-graphics video needs particles, "make it sparkle/explode/burn/smoke", emitters synced to beats, loading effects made in the quarks.art visual editor, or when a particle shot must render identically every time for ffmpeg stitching.
---

# three.quarks: particles and VFX for three.js video

three.quarks is a batched particle engine for three.js (Unity Shuriken-style: emitters, shapes,
"over life" behaviors, bursts, sub-emitters, trails, sprite sheets). One `BatchedRenderer`
draws every system with very few draw calls. Effects can be authored in code or in the visual
editor at quarks.art/create and loaded as JSON.

Current upstream: **three.quarks 0.18.0** (monorepo: `three.quarks`, `quarks.core`,
`quarks.r3f`, `quarks.nodes`). Peer dependency **three >= 0.182**. 0.18 adds a WebGPU batch
renderer under `three.quarks/webgpu` (TSL node materials, also runs on WebGPURenderer's WebGL2
fallback).

## Install

```bash
npm install three three.quarks              # vanilla three.js
npm install three three.quarks quarks.r3f   # React Three Fiber (r3f >= 8, react >= 18)
```

The package logs a "powered by three.quarks" console banner on import; harmless in captures.

## Minimal working example (vanilla, WebGL)

```js
import * as THREE from 'three';
import {
  BatchedRenderer, ParticleSystem, ConeEmitter, RenderMode,
  ConstantValue, IntervalValue, ColorRange, ColorOverLife, Gradient,
  SizeOverLife, PiecewiseBezier, Bezier, ApplyForce,
} from 'three.quarks';

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(1920, 1080);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, 16 / 9, 0.1, 200);
camera.position.set(0, 3, 12);

const batch = new BatchedRenderer();
scene.add(batch);

const tex = new THREE.TextureLoader().load('/textures/soft_dot.png');
const fire = new ParticleSystem({
  duration: 2,
  looping: true,
  startLife: new IntervalValue(0.6, 1.2),
  startSpeed: new IntervalValue(2, 4),
  startSize: new IntervalValue(0.3, 0.7),
  startColor: new ColorRange(new THREE.Vector4(1, 0.8, 0.3, 1), new THREE.Vector4(1, 0.4, 0.1, 1)),
  worldSpace: true,
  maxParticle: 2000,
  emissionOverTime: new ConstantValue(120),
  shape: new ConeEmitter({ radius: 0.3, angle: 0.25 }),
  material: new THREE.MeshBasicMaterial({
    map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  }),
  renderMode: RenderMode.BillBoard,
});
// Gradient(colorStops: [Vector3 rgb, t][], alphaStops: [alpha, t][])
fire.addBehavior(new ColorOverLife(new Gradient(
  [[new THREE.Vector3(1, 0.9, 0.5), 0], [new THREE.Vector3(1, 0.2, 0.05), 1]],
  [[1, 0], [0, 1]],
)));
fire.addBehavior(new SizeOverLife(new PiecewiseBezier([[new Bezier(1, 0.9, 0.5, 0), 0]])));
fire.addBehavior(new ApplyForce(new THREE.Vector3(0, 1, 0), new ConstantValue(2)));
fire.emitter.rotation.x = -Math.PI / 2;   // cones emit along local +Z; tilt to point up
scene.add(fire.emitter);                  // emitter MUST be under a Scene (see pitfalls)
batch.addSystem(fire);

// Interactive preview only. For video export use the frame clock below.
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  batch.update(clock.getDelta());
  renderer.render(scene, camera);
});
```

Upstream examples import `Vector3`/`Vector4` from `three`; quarks.core also exports its own
math types, both work. Note the quarks.r3f README shows `Gradient` with `Vector4` stops, but the
0.18 source signature is `Gradient(color: [Vector3, t][], alpha: [number, t][])`: follow the source.

## Key patterns

**Parameters** (`ParticleSystem` constructor): `duration`, `looping`, `prewarm`, `autoDestroy`,
`startLife`, `startSpeed`, `startSize`, `startRotation`, `startColor`, `startLength`
(trails), `emissionOverTime`, `emissionOverDistance`, `emissionBursts`, `shape`, `material`
(required), `renderMode`, `behaviors`, `worldSpace`, `maxParticle`, `instancingGeometry`
(mesh particles), `startTileIndex` + `uTileCount`/`vTileCount` (sprite sheets), `renderOrder`,
`layers`, `speedFactor`.

**Value generators**: `ConstantValue(v)`, `IntervalValue(a, b)` (random per particle),
`PiecewiseBezier([[new Bezier(p0,p1,p2,p3), tStart], ...])` (curve over life / over duration).
Colors: `ConstantColor(Vector4)`, `ColorRange(a, b)`, `RandomColor(a, b)`, `Gradient(...)`.

**Bursts** (explosions, beat hits):
```js
emissionOverTime: new ConstantValue(0),
emissionBursts: [{ time: 0, count: new ConstantValue(200), cycle: 1, interval: 0.01, probability: 1 }],
```
`probability < 1` rolls `Math.random()` per burst: keep it at 1 for repeatable renders, or seed
(see below).

**Behaviors** (`ps.addBehavior(...)` or `behaviors: [...]`): `ColorOverLife`, `SizeOverLife`,
`SpeedOverLife`, `RotationOverLife`, `Rotation3DOverLife`, `FrameOverLife` (flipbooks),
`ApplyForce(dir, magnitude)`, `GravityForce(center, magnitude)`, `OrbitOverLife(speed, axis)`,
`Noise(frequency, power, posAmount?, rotAmount?)`, `TurbulenceField(scale, octaves,
velocityMultiplier, timeScale)`, `LimitSpeedOverLife`, `ColorBySpeed`, `SizeBySpeed`,
`RotationBySpeed`, `ChangeEmitDirection`, `EmitSubParticleSystem`, `WidthOverLength` (trails),
`ApplyCollision`, `ApplySequences`. Constructor signatures: [references/api-cheatsheet.md](references/api-cheatsheet.md).

**Emitter shapes**: `PointEmitter`, `SphereEmitter`, `HemisphereEmitter`, `ConeEmitter`,
`CircleEmitter`, `DonutEmitter`, `RectangleEmitter`, `GridEmitter`, `MeshSurfaceEmitter`
(emit from a model's surface). Options objects take `radius`, `arc`, `thickness`, `angle`,
`mode` (`EmitterMode.Random` etc.), `spread`, `speed`.

**Render modes** (`RenderMode`): `BillBoard`, `StretchedBillBoard` (sparks, rain),
`Mesh`, `Trail` (ribbons), plus `VerticalBillBoard` / `HorizontalBillBoard`.

**Playback control**: `ps.play()`, `ps.pause()`, `ps.stop()`, `ps.restart()`, `ps.endEmit()`,
`ps.time` (get/set emission time), `ps.dispose()`, `ps.clone()`, events via
`ps.addEventListener('emitEnd', cb)`. For whole loaded effects use `QuarksUtil.play/pause/
stop/restart/endEmit/setAutoDestroy(obj)` and `QuarksUtil.addToBatchRenderer(obj, batch)`.

**Editor JSON**:
```js
import { QuarksLoader, QuarksUtil } from 'three.quarks';
new QuarksLoader().load('/vfx/explosion.json', (effect) => {
  QuarksUtil.addToBatchRenderer(effect, batch);
  scene.add(effect);
  QuarksUtil.play(effect);
});
```

**React Three Fiber** (`quarks.r3f`): `<QuarksProvider>` inside `<Canvas>`, then
`<ParticleSystem duration looping startLife={[1,2]} startSpeed={[2,4]} startSize={0.5}
startColor={{r:1,g:0.5,b:0.2,a:1}} emissionOverTime={40} shape={memoShape}
behaviors={memoBehaviors} renderMode={RenderMode.BillBoard} autoPlay />` (memoize shapes and
behaviors with `useMemo`). Ref API: `play/pause/restart/stop`, `.system`, `.emitter`. Hooks:
`useQuarks()` (the batch renderer), `useParticleSystem(props)`, `useQuarksEffect(url)` +
`<QuarksEffect url=...>` (Suspense, `.preload(url)`).

**WebGPU**: `import { BatchedRenderer } from 'three.quarks/webgpu'` with three's
`WebGPURenderer` (`await renderer.init()`), `new BatchedRenderer({ target: 'desktop' | 'mobile'
| 'auto' })`. Same systems/behaviors/JSON. Use `QuarksCompositor(renderer, batch)` and
`compositor.render(scene, camera)` if overlapping transparent particles must blend exactly like
WebGL. In R3F: `<QuarksProvider createBatchedRenderer={() => new WebGPUBatchedRenderer({target:'auto'})}>`.
For video, prefer `target: 'desktop'` (full fidelity; `auto` can pick a different profile per machine).

## Deterministic rendering for video export

Particles are a **stateful simulation** with **unseeded randomness**. Three rules:

1. **Seed `Math.random`.** quarks has no seed option; `IntervalValue`, emitter shapes, burst
   probability etc. call the global `Math.random()`. Replace it with a seeded PRNG *before*
   constructing or loading any system, and re-seed whenever you restart the simulation:
   ```js
   function mulberry32(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0;
     let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
     return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
   const seed = (s) => { Math.random = mulberry32(s); };
   seed(1337);
   ```
2. **Step with a fixed timestep from a frame clock, never `clock.getDelta()`/rAF.**
   `batch.update(1 / FPS)` once per output frame (or `SUBSTEPS` smaller steps for fast
   motion). Internally `update` clamps any delta above 0.1 s, so never "jump" with a big delta.
3. **You cannot seek; replay.** State at frame N depends on frames 0..N-1. Render frames in
   order. If the host asks for an arbitrary frame (Remotion scrubbing, parallel render
   workers), reset and re-simulate from frame 0 (cache: if `N === last + 1` step once,
   else `seed(S)`, `restart()`, step N times). Pre-roll a few seconds of steps if the shot
   must open mid-effect (or use `prewarm: true` on looping systems; prewarm runs at a fixed
   internal 60 fps). Do not use `autoDestroy`/`setAutoDestroy` on replayable shots: a disposed
   system cannot be restarted. `QuarksUtil.restart(scene)` restarts every system under `scene`.

Headless frame loop (page side), driven by Playwright/Puppeteer:

```js
const FPS = 30, SUBSTEPS = 2;
let frame = -1;
window.renderFrame = (n) => {            // call with n = 0,1,2,... in order
  if (n !== frame + 1) { seed(1337); QuarksUtil.restart(scene); frame = -1;
    for (let i = 0; i < n; i++) stepOnce(); }
  else stepOnce();
  frame = n;
  renderer.render(scene, camera);
  return renderer.domElement.toDataURL('image/png');   // needs preserveDrawingBuffer:true
};
function stepOnce() {
  for (let s = 0; s < SUBSTEPS; s++) batch.update(1 / (FPS * SUBSTEPS));
  // animate camera/emitters from (frame / FPS) here, not from wall-clock time
}
```

Node side: loop `n` from 0 to `durationSec * FPS - 1`, `await page.evaluate(n => renderFrame(n), n)`,
write each PNG to `frames/%05d.png`, then
`ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 out.mp4`
(see `video-studio:ffmpeg`). Launch Chromium with GPU flags or ANGLE; SwiftShader works but is slow.

**quarks.r3f in a frame-driven host**: `QuarksProvider` updates with r3f's `useFrame` delta,
which is wall-clock based. For exports, skip the provider, create a `BatchedRenderer` yourself
(`useMemo`, add to scene with `<primitive object={batch} />`) and call
`batch.update(1/fps)` from your own frame-indexed effect. **Remotion**: inside
`@remotion/three`'s `<ThreeCanvas>`, compute everything from `useCurrentFrame()` and use the
replay cache above (Remotion may render frames out of order across tabs).

## Performance pitfalls

- **Emitter not in a Scene gets disposed.** On update, a system whose emitter's root parent is
  not a `Scene` disposes itself. Add `ps.emitter` to the scene before the first update.
- **`material` is required** and its settings (blending, transparent, map, side) define the
  batch. Systems sharing material + render mode batch together; every distinct combo is
  another draw call. Reuse textures/material settings; use sprite sheets instead of many maps.
- Set `maxParticle` realistically; huge `emissionOverTime` x long `startLife` = fill-rate cost.
  Additive full-screen smoke at 4K is the usual frame-time killer: smaller sizes, fewer layers.
- Use `depthWrite: false` for transparent sprites to avoid sorting artefacts.
- Soft particles (WebGL) need a depth pre-pass and `batch.setDepthTexture(tex)`; WebGPU reads
  depth automatically. Skip unless sprites visibly clip geometry.
- `layers` changes need `ps.neededToUpdateRender = true` (per source docs).
- Mesh particles with `MeshStandardMaterial` need scene lights; unlit `MeshBasicMaterial` is cheapest.
- Bloom pairs well with additive particles: push colors above 1 and use
  `video-studio:react-postprocessing` (or the `webgpu-threejs-tsl` plugin's bloom on WebGPU).

## Hands off to

- `video-studio:librosa` - beat/onset JSON -> schedule `emissionBursts` or `restart()` on hits; map energy to `emissionOverTime`.
- `video-studio:react-postprocessing` - bloom, DOF, chromatic aberration over the particle pass.
- `video-studio:tweakpane` - live sliders for rate/size/color/forces, export the preset JSON.
- `video-studio:ffmpeg` - stitch captured PNGs, encode, mux audio.
- `video-studio:effectcraft` - composite rendered particle plates (alpha PNG sequences) over footage.
- `video-studio:openverse` - whooshes/impacts to layer under bursts.
- `video-studio:whisperx` - word timings to trigger particles on spoken words.
- `video-studio:manim` - when the shot is a maths explainer rather than a 3D VFX scene.
- `video-studio:video-studio` - the pipeline router.
- Plugins: `remotion` (`@remotion/three` compositions), `hyperframes` (HTML-to-video),
  `webgpu-threejs-tsl` (WebGPURenderer/TSL, compute particles), `shader-skills` (custom GLSL sprites/SDFs).

Full constructor cheat sheet: [references/api-cheatsheet.md](references/api-cheatsheet.md).

Source & license: [Alchemist0823/three.quarks](https://github.com/Alchemist0823/three.quarks), MIT License. Docs: https://quarks.art/ . Verified against v0.18.0 source.
