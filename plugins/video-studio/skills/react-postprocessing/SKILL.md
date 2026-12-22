---
name: react-postprocessing
description: Add a cinematic finishing pass (bloom, depth of field, chromatic aberration, film grain/noise, vignette, tone mapping, LUT color grading, SMAA/FXAA, glitch, god rays, N8AO ambient occlusion, custom shader effects) to React Three Fiber scenes with @react-three/postprocessing, and render it deterministically for video export, including inside Remotion's @remotion/three ThreeCanvas. Use when a 3D/motion video needs "glow", "cinematic look", "film grain", "lens effects", "color grade", "make it pop", "depth of field", or post effects in an R3F or Remotion 3D composition.
---

# react-postprocessing: the cinematic finish for R3F frames

`@react-three/postprocessing` wraps pmndrs `postprocessing` for React Three Fiber. You declare
effects inside `<EffectComposer>`; consecutive effects are merged into as few full-screen passes
as possible (one shader per `EffectPass`), which is much cheaper than three's stock
`EffectComposer` chains.

Current upstream: **@react-three/postprocessing 3.2.2**, built on **postprocessing 6.39.x**.
v3 peers: `react ^19`, `@react-three/fiber >= 9.7`, `three >= 0.156`, `postprocessing ^6.36`.
Projects still on R3F 8 / React 18 must stay on **@react-three/postprocessing 2.x**
(2.19.1 is the last; peers `@react-three/fiber ^8`, `react ^18`). WebGL only: for
`WebGPURenderer` use three's TSL post-processing (`webgpu-threejs-tsl` plugin) instead.

## Install

```bash
npm install three @react-three/fiber @react-three/postprocessing postprocessing
```

`postprocessing` is a peer dependency; enum values (`BlendFunction`, `KernelSize`,
`ToneMappingMode`, `GlitchMode`, `VignetteTechnique`, `Resolution`) are imported from it.

## Minimal working example

```jsx
import { Canvas } from '@react-three/fiber'
import { EffectComposer, Bloom, DepthOfField, ChromaticAberration, Noise, Vignette, ToneMapping }
  from '@react-three/postprocessing'
import { BlendFunction, ToneMappingMode } from 'postprocessing'

export default function Shot() {
  return (
    <Canvas gl={{ preserveDrawingBuffer: true }} camera={{ position: [0, 1, 6], fov: 40 }}>
      <color attach="background" args={['#05060a']} />
      <mesh>
        <torusKnotGeometry args={[1, 0.3, 256, 32]} />
        {/* glows: color pushed above 1 and not tone-mapped */}
        <meshStandardMaterial color="#222" emissive="#ff5a1f" emissiveIntensity={3} toneMapped={false} />
      </mesh>
      <ambientLight intensity={0.3} />
      <EffectComposer multisampling={4}>
        <DepthOfField focusDistance={6} focusRange={2} bokehScale={3} />
        <Bloom mipmapBlur intensity={1.2} luminanceThreshold={1} luminanceSmoothing={0.2} />
        <ChromaticAberration offset={[0.0008, 0.0006]} radialModulation modulationOffset={0.3} />
        <Noise premultiply blendFunction={BlendFunction.SOFT_LIGHT} opacity={0.35} />
        <Vignette offset={0.3} darkness={0.7} />
        <ToneMapping mode={ToneMappingMode.AGX} />
      </EffectComposer>
    </Canvas>
  )
}
```

The README's older example uses `focalLength`/`height` on `DepthOfField`; current docs mark
`focalLength`, `worldFocusDistance`, `worldFocusRange`, `width`, `height` and `blur` as
deprecated. Use `focusDistance` / `focusRange` (world units) or `target`.

## Key patterns

**EffectComposer props**: `enabled`, `depthBuffer`, `stencilBuffer`, `enableNormalPass`
(only for `SSAO`), `autoClear`, `autoRenderToScreen`, `multisampling` (MSAA samples; set `0`
when using `SMAA`/`FXAA`), `frameBufferType` (defaults to `HalfFloatType`), `resolutionScale`,
`renderPriority` (default 1), `camera`, `scene`, `renderPass` (custom first pass), `mergeMode`
(`'auto'` default: merge consecutive effects, max one convolution effect per pass; `'all'`;
`'none'`). `ref` gives the underlying `postprocessing` `EffectComposer`.

**Order matters.** Effects run in JSX order. Typical film chain: AO -> DOF -> Bloom ->
chromatic aberration / lens distortion -> grade (LUT, HueSaturation, BrightnessContrast) ->
ToneMapping -> Noise (grain) -> Vignette -> SMAA. Convolution effects (DOF, Bloom-like blur,
SMAA) each force a new pass in `'auto'` mode, which is correct; do not set `mergeMode="all"`
unless you have verified the combination.

**Tone mapping moves into the chain.** While a composer is mounted it sets
`gl.toneMapping = NoToneMapping` (restored on unmount). Add `<ToneMapping mode={...} />`
(default mode `AGX`; also `ACES_FILMIC`, `NEUTRAL`, `CINEON`, `REINHARD`, ...) near the end, or the image stays
linear-looking and highlights clip.

**Selective bloom without Selection**: bloom is driven by luminance. With
`luminanceThreshold={1}` nothing glows unless its color exceeds 1: use `emissiveIntensity > 1`
or `color={[2, 0.5, 0]}` **with `toneMapped={false}`** on that material. `<SelectiveBloom>` with
`<Selection>`/`<Select>` exists but costs an extra render.

**Animate effect params from the frame**, not with timers. Every prop is live: pass
`intensity={bloomCurve(frame)}`, or grab `ref` and set the effect's properties in your frame
handler. Drive DOF focus with `target={[x, y, z]}` (world position) for rack-focus moves.

**EffectGroup**: `<EffectGroup enabled={flag}>...</EffectGroup>` merges its children into one
pass with a cheap `enabled` toggle (good for A/B looks or turning grain off for a clean plate).
`N8AO` is a standalone pass with its own `enabled` prop and cannot be grouped.

**Custom effects**: `createEffectComponent(SomeEffect)` for zero-arg `postprocessing` effects
(all constructor options become live props); for your own GLSL, extend `Effect` from
`postprocessing` with a `mainImage` fragment and uniforms, then wrap it the same way. For
effects needing constructor args use `useMemo` + `useLiveDefaults` + `useDispose` +
`<primitive object={effect} />`. Details and the full effect catalog:
[references/effects-catalog.md](references/effects-catalog.md).

## Deterministic rendering for video export

`EffectComposer` renders inside R3F's `useFrame` and calls `composer.render(delta)`. Time-based
effects advance a `time` uniform by that delta (`Noise` grain is `rand(uv * (1.0 + time))`),
`Glitch` schedules glitches with random delays, adaptive `ToneMapping` adapts over time, and
`Autofocus` smooths with `smoothTime`. Everything else is a pure function of the frame.

1. **Own the clock.** Outside Remotion use `<Canvas frameloop="never">` and step it yourself.
   In R3F 9, `advance(timestamp)` with `frameloop="never"` sets
   `delta = timestamp - clock.elapsedTime` and `elapsedTime = timestamp`, so passing
   **seconds** gives exact deltas:
   ```jsx
   function FrameDriver({ fps = 30 }) {
     const advance = useThree((s) => s.advance)
     useEffect(() => {
       window.renderFrame = (n) => {           // call 0,1,2,... from Playwright
         window.__frame = n                    // scene components read this, not Date.now()
         advance(n / fps)                      // runs useFrame subscribers + composer
         return document.querySelector('canvas').toDataURL('image/png')
       }
     }, [advance, fps])
     return null
   }
   ```
   Then `ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 out.mp4`.
   `preserveDrawingBuffer: true` (or reading pixels inside the same task) is needed for
   `toDataURL`/screenshots to see the composed frame.
2. **Avoid or pin time-varying effects.** Use a fixed `ToneMapping` mode (`AGX`, `ACES_FILMIC`, `NEUTRAL`; not `REINHARD2_ADAPTIVE`/`adaptive`). Use
   `<DepthOfField target=...>` animated from the frame instead of `<Autofocus>`, or use its
   `manual` prop and call its `update(delta, true)` yourself. Drive `<Glitch>` by toggling
   `active` from the frame number (and seed `Math.random` if you keep `GlitchMode.SPORADIC`).
   For bit-identical grain, write a small custom grain effect whose seed uniform is set from the
   frame index (pattern in the catalog reference).
3. **Render in order, at final resolution.** Effects that downsample (Bloom mip chain, DOF at
   `resolutionScale` 0.5) look different at other sizes, so preview and export at the same size
   and DPR (`<Canvas dpr={1}>` for export).

### Inside Remotion (`@remotion/three`)

Remotion's docs state that during rendering `<ThreeCanvas>` sets `frameloop="never"` and draws
after children commit each Remotion frame, and that "each requested draw runs the normal React
Three Fiber pipeline, including `useFrame()` subscribers and postprocessing". So an
`<EffectComposer>` placed inside `<ThreeCanvas width={w} height={h}>` works as-is:

```tsx
import { ThreeCanvas } from '@remotion/three'
import { useCurrentFrame, useVideoConfig, interpolate } from 'remotion'
import { EffectComposer, Bloom, Vignette, ToneMapping } from '@react-three/postprocessing'

export const Glow: React.FC = () => {
  const frame = useCurrentFrame()
  const { width, height } = useVideoConfig()
  const bloom = interpolate(frame, [0, 30, 60], [0, 2, 0.8], { extrapolateRight: 'clamp' })
  return (
    <ThreeCanvas width={width} height={height}>
      <Scene frame={frame} />
      <EffectComposer multisampling={0}>
        <Bloom mipmapBlur intensity={bloom} luminanceThreshold={1} />
        <ToneMapping />
        <Vignette darkness={0.6} />
      </EffectComposer>
    </ThreeCanvas>
  )
}
```

Caveats (from Remotion source/docs): `ThreeCanvas` calls `advance(performance.now())`, so the
`delta` your `useFrame` callbacks and the composer receive is wall-clock based, and a late scene
change can draw the same frame twice. Animate only from `useCurrentFrame()`, treat `Noise`/
`Glitch` time as non-deterministic (see above), and keep R3F/postprocessing versions compatible
with the `@remotion/three` version you install. For local renders Remotion recommends
`Config.setChromiumOpenGlRenderer('angle')` in `remotion.config.ts` (`chromiumOptions.gl:
'angle'` for Node APIs). See the `remotion` plugin for composition setup.

## Performance pitfalls

- Every convolution effect is a full-screen pass. DOF + Bloom + SSAO/N8AO + SMAA at 4K is
  heavy; prefer `mipmapBlur` bloom, `N8AO` with `halfRes`, and render once offline rather than
  chasing realtime.
- `multisampling` (MSAA) costs memory per render target; set `multisampling={0}` and use
  `<SMAA />` when you already have many passes or are on SwiftShader/headless GPUs.
- Do not mount/unmount effects per frame (rebuilds passes and shaders). Toggle with
  `opacity`, `EffectGroup enabled`, or `blendFunction={BlendFunction.SKIP}`.
- Bloom on everything: low `luminanceThreshold` washes the frame. Keep threshold ~1 and make
  specific materials HDR.
- `enableNormalPass` adds a whole scene render: only for `SSAO`.
- `frameBufferType` HalfFloat is needed for HDR bloom; UnsignedByte bands and clips.
- Transparent particles (three.quarks) and depth effects: sprites with `depthWrite: false` are
  invisible to DOF/SSAO depth, so they will not blur by distance.

## Hands off to

- `video-studio:three-quarks` - particles under the bloom/grain pass.
- `video-studio:tweakpane` - sliders for bloom/DOF/grain while look-developing; export JSON preset.
- `video-studio:librosa` - energy/onset curves -> bloom intensity, aberration offset, glitch `active`.
- `video-studio:ffmpeg` - stitch frames, encode, add audio; LUT/grain can also be done there.
- `video-studio:effectcraft` - compositing of rendered plates after the 3D pass.
- `video-studio:whisperx`, `video-studio:openverse`, `video-studio:manim`, `video-studio:video-studio` (router).
- Plugins: `remotion` (`@remotion/three` compositions), `hyperframes`,
  `webgpu-threejs-tsl` (WebGPU post-processing with TSL), `shader-skills` (GLSL for custom effects).

Effect-by-effect props and custom effect recipes: [references/effects-catalog.md](references/effects-catalog.md).

Source & license: [pmndrs/react-postprocessing](https://github.com/pmndrs/react-postprocessing), MIT License, built on [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing) (Zlib License). Docs: https://docs.pmnd.rs/react-postprocessing . Verified against v3.2.2.
