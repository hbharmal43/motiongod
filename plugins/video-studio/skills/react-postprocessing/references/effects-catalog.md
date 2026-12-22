# @react-three/postprocessing 3.2.2 effects catalog

All components import from `@react-three/postprocessing`; enums (`BlendFunction`, `KernelSize`,
`Resolution`, `ToneMappingMode`, `GlitchMode`, `VignetteTechnique`, `SMAAPreset`,
`EdgeDetectionMode`, `PredicationMode`) import from `postprocessing`. Every effect also accepts
`blendFunction`, `opacity` and `ref` (the underlying `postprocessing` effect instance).
Defaults below are from the upstream docs pages (`docs/effects/*.mdx`) at v3.2.2.

## Film / lens look

| Component | Key props (default) | Notes |
|---|---|---|
| `Bloom` | `intensity` (1), `luminanceThreshold` (0.9), `luminanceSmoothing` (0.025), `mipmapBlur` (false), `radius`, `levels`, `kernelSize`, `resolutionScale/X/Y` | Glow comes from HDR colors; use `toneMapped={false}` materials with color > 1 |
| `SelectiveBloom` | `selection`, `lights`, `selectionLayer` (10), `inverted`, `ignoreBackground`, `luminanceThreshold` (1), `mipmapBlur` (true), `intensity` (1), `radius` (0.85), `levels` (8) | Needs `<Selection>`/`<Select enabled>` wrappers or refs; extra render |
| `DepthOfField` | `focusDistance` (3, world units), `focusRange` (2), `bokehScale` (1), `target` (Vector3, overrides focusDistance), `depthTexture`, `resolutionScale` (0.5) | `focalLength`, `worldFocus*`, `width`, `height`, `blur` deprecated |
| `Autofocus` | DOF props + `target`, `mouse`, `debug`, `manual`, `smoothTime` | Ref API `{ dofRef, hitpoint, update(delta, updateTarget) }`; smoothing is time-based |
| `ChromaticAberration` | `offset` ([0.001, 0.0005]), `radialModulation` (false), `modulationOffset` (0.15) | Keep offsets tiny (< 0.003) |
| `LensDistortion` | `distortion` ([0,0]), `principalPoint` ([0,0]), `focalLength` ([1,1]), `skew` (0) | Barrel/pincushion |
| `Vignette` | `offset` (0.5), `darkness` (0.5), `technique` (`VignetteTechnique.DEFAULT`) | `eskil` deprecated |
| `Noise` | `premultiply` (false), `blendFunction` (SCREEN) | Grain uses composer `time`; see frame-seeded grain below |
| `ToneMapping` | `mode` (`ToneMappingMode.AGX`), `whitePoint` (4), `middleGrey` (0.6), `minLuminance`, `averageLuminance`, `adaptationRate`, `resolution` | Modes: LINEAR, REINHARD, REINHARD2, REINHARD2_ADAPTIVE, UNCHARTED2, OPTIMIZED_CINEON, CINEON, ACES_FILMIC, AGX, NEUTRAL. `adaptive`, `maxLuminance` deprecated |
| `TiltShift2` | `blur` (0.15), `taper` (0.5), `start` ([0.5,0]), `end` ([0.5,1]), `samples` (10), `direction` ([1,1]) | Miniature look; `TiltShift` is the older variant |
| `GodRays` | `sun` (mesh ref, required), `samples` (60), `density` (0.96), `decay` (0.9), `weight` (0.4), `exposure` (0.6), `clampMax` (1), `blur` (true), `kernelSize` (SMALL) | Sun must be a mesh with a ref |
| `LensFlare` | see `docs/effects/lensflare.mdx` | |

## Color grading

| Component | Key props (default) | Notes |
|---|---|---|
| `LUT` | `lut` (Texture, required), `tetrahedralInterpolation` (false), `blendFunction` (SRC) | Load .cube via `LUTCubeLoader` from `postprocessing` (e.g. with `useLoader`) |
| `HueSaturation` | `hue` (0, radians), `saturation` (0, -1..1) | |
| `BrightnessContrast` | `brightness`, `contrast` (-1..1) | |
| `Sepia` | `intensity` (1) | |
| `ColorAverage`, `ColorDepth`, `Ramp` | see docs | Stylised grades / posterise |

## Stylised / graphic

`Glitch` (`active` (true), `delay` ([1.5,3.5]), `duration` ([0.6,1]), `strength` ([0.3,1]),
`mode` (`GlitchMode.SPORADIC`), `ratio` (0.85), `columns` (0.05), `dtSize` (64),
`perturbationMap`, `chromaticAberrationOffset`), `Pixelation` (`granularity`, component
default 5), `Scanline` (`density` 1.25, OVERLAY), `DotScreen`, `Halftone`,
`ASCII`, `Kuwahara` (painterly), `Linocut`, `Grid`, `Water`, `Texture` (overlay a texture),
`ShockWave` (`position`, `speed` 2, `maxRadius` 1, `waveSize` 0.2, `amplitude` 0.05; check `ShockWave.tsx` for how it is triggered), `Outline`
(needs `<Selection>` or `selection` refs), `Depth` (debug view).

## AO and AA

| Component | Notes |
|---|---|
| `N8AO` | Standalone pass (not mergeable). Props: `aoRadius`, `distanceFalloff`, `intensity`, `quality` (`'performance' \| 'low' \| 'medium' \| 'high' \| 'ultra'`), `aoSamples`, `denoiseSamples`, `denoiseRadius`, `color`, `halfRes`, `depthAwareUpsampling`, `screenSpaceRadius`, `renderMode` (0-4), `enabled` |
| `SSAO` | Requires `<EffectComposer enableNormalPass>`. Many props (`samples` 30, `rings` 4, `radius` 20, `intensity` 1, `bias` 0.5, ...) |
| `SMAA` | `preset` (`SMAAPreset.MEDIUM`), `edgeDetectionMode`, `predicationMode`. Set composer `multisampling={0}` |
| `FXAA` | Cheaper AA; also with `multisampling={0}` |

## Passes / helpers exported

`EffectComposer`, `EffectGroup`, `Selection`, `Select`, `createEffectComponent`, `wrapEffect`
(older helper), `useLiveDefaults`, `useDispose` (from `util`), `DepthPicking` pass, `N8AO`.

## Recipe: frame-seeded film grain (bit-identical across renders)

```jsx
import { Effect, BlendFunction } from 'postprocessing'
import { Uniform } from 'three'
import { createEffectComponent } from '@react-three/postprocessing'

const frag = /* glsl */ `
uniform float seed;
uniform float amount;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  float n = hash(uv * 1000.0) - 0.5;
  outputColor = vec4(inputColor.rgb + n * amount, inputColor.a);
}`

class FrameGrainEffect extends Effect {
  constructor({ seed = 0, amount = 0.06, blendFunction = BlendFunction.NORMAL } = {}) {
    super('FrameGrainEffect', frag, {
      blendFunction,
      uniforms: new Map([['seed', new Uniform(seed)], ['amount', new Uniform(amount)]]),
    })
  }
  get seed() { return this.uniforms.get('seed').value }
  set seed(v) { this.uniforms.get('seed').value = v }
  get amount() { return this.uniforms.get('amount').value }
  set amount(v) { this.uniforms.get('amount').value = v }
}
export const FrameGrain = createEffectComponent(FrameGrainEffect)

// usage: <FrameGrain seed={frame * 0.618} amount={0.05} />
```

`createEffectComponent` makes constructor options live props, which assign through the setters
above. This recipe is original to this repo (pattern from the upstream custom-effects doc);
test it in your setup.

## Recipe: rack focus driven by frame

```jsx
const t = Math.min(1, Math.max(0, (frame - 30) / 24))
const focus = new THREE.Vector3().lerpVectors(nearSubject, farSubject, easeInOut(t))
<DepthOfField target={focus} focusRange={1.5} bokehScale={4} />
```

## Recipe: beat-synced bloom pulse

```jsx
// beats: frame numbers from video-studio:librosa's beatmap.json
const since = frame - (beats.filter((b) => b <= frame).at(-1) ?? -999)
const pulse = Math.exp(-since / 6)          // decays over ~6 frames
<Bloom mipmapBlur luminanceThreshold={1} intensity={0.8 + 1.5 * pulse} />
```
