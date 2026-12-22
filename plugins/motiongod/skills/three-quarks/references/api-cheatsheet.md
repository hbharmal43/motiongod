# three.quarks 0.18 API cheat sheet

Signatures read from `packages/quarks.core/src` and `packages/three.quarks/src` at v0.18.0.
Everything is importable from `'three.quarks'` (it re-exports `quarks.core`). WebGPU variants
of the renderer live in `'three.quarks/webgpu'`.

## Value generators (`ValueGenerator` / `FunctionValueGenerator`)

| Class | Use |
|---|---|
| `new ConstantValue(v)` | fixed number |
| `new IntervalValue(a, b)` | random in [a, b], rolled once per particle at spawn (`Math.random`) |
| `new PiecewiseBezier([[new Bezier(p0, p1, p2, p3), tStart], ...])` | curve over particle life (behaviors) or over system duration (start* params) |

Function generators are what `*OverLife` behaviors expect; constants/intervals are fine for
`start*` params.

## Color generators

| Class | Use |
|---|---|
| `new ConstantColor(new Vector4(r, g, b, a))` | fixed color |
| `new ColorRange(a: Vector4, b: Vector4)` | random lerp between two colors |
| `new RandomColor(a: Vector4, b: Vector4)` | random color between a and b |
| `new Gradient(color: [Vector3, t][], alpha: [number, t][])` | over-life gradient (`ColorOverLife`, `ColorBySpeed`) |
| `RandomColorBetweenGradient` | random pick between two gradients (see source) |

Colors are 0..1 floats. Values > 1 with additive blending feed bloom nicely.

## Rotation generators

`AxisAngleGenerator`, `EulerGenerator`, `RandomQuatGenerator` for `startRotation` on mesh
particles / `Rotation3DOverLife`.

## Behaviors (constructor arguments)

| Behavior | Arguments |
|---|---|
| `ColorOverLife` | `(color: FunctionColorGenerator)` |
| `SizeOverLife` | `(size: FunctionValueGenerator \| Vector3Generator)` |
| `SpeedOverLife` | `(speed: FunctionValueGenerator)` |
| `RotationOverLife` | `(angularVelocity: ValueGenerator \| FunctionValueGenerator)` |
| `Rotation3DOverLife` | `(angularVelocity: RotationGenerator)` |
| `FrameOverLife` | `(frame: FunctionValueGenerator)` sprite-sheet frame index over life |
| `ApplyForce` | `(direction: Vector3, magnitude: ValueGenerator)` |
| `GravityForce` | `(center: Vector3, magnitude: number)` attractor |
| `OrbitOverLife` | `(orbitSpeed, axis = new Vector3(0, 1, 0))` |
| `Noise` | `(frequency, power, positionAmount = ConstantValue(1), rotationAmount = ConstantValue(0))` |
| `TurbulenceField` | `(scale: Vector3, octaves: number, velocityMultiplier: Vector3, timeScale: Vector3)` |
| `LimitSpeedOverLife` | `(speed: FunctionValueGenerator, dampen: number)` |
| `ColorBySpeed` | `(color: FunctionColorGenerator, speedRange: IntervalValue)` |
| `SizeBySpeed` | `(size, speedRange: IntervalValue)` |
| `RotationBySpeed` | `(angularVelocity, speedRange: IntervalValue)` |
| `ChangeEmitDirection` | `(angle: ValueGenerator)` |
| `WidthOverLength` | `(width: FunctionValueGenerator)` trails |
| `ApplyCollision` | `(resolver: PhysicsResolver, bounce: number)` |
| `EmitSubParticleSystem` | `(particleSystem, useVelocityAsBasis: boolean, subParticleSystem: IEmitter \| undefined, mode = SubParticleEmitMode.Frame, emitProbability = 1)`; modes `Death`, `Birth`, `Frame` |
| `ApplySequences` | texture sequencer (see `sequencers/`) |

`emitProbability < 1` is another `Math.random` call: seed it for repeatable renders.

## Emitter shapes (options objects)

| Shape | Options |
|---|---|
| `PointEmitter()` | none |
| `SphereEmitter({...})` | `radius, arc, thickness, mode, spread, speed` |
| `HemisphereEmitter({...})` | `radius, arc, thickness, mode, spread, speed` |
| `ConeEmitter({...})` | `radius, arc, thickness, angle (0..PI/2), mode, spread, speed` |
| `CircleEmitter({...})` | `radius, arc, thickness, mode, spread, speed` |
| `DonutEmitter({...})` | `radius, arc, thickness, donutRadius, mode, spread, speed` |
| `RectangleEmitter({...})` | `width, height, thickness, mode, spread, speed` |
| `GridEmitter({...})` | `width, height, column, row` |
| `MeshSurfaceEmitter(geometry?)` | emit from a mesh's surface |

`EmitterMode`: `Random`, `Loop`, `PingPong`, `Burst` (for shapes with an `arc`; `Random` is the
default). Non-random modes step around the arc instead of sampling it randomly; check the shape's
source for exact behaviour before relying on it.

## Bursts

```js
emissionBursts: [
  { time: 0.0, count: new ConstantValue(150), cycle: 1, interval: 0.01, probability: 1 },
  { time: 0.5, count: new IntervalValue(40, 60), cycle: 3, interval: 0.1, probability: 1 },
]
```

## RenderMode

`BillBoard` (0), `StretchedBillBoard` (1), `Mesh` (2), `Trail` (3), `HorizontalBillBoard` (4),
`VerticalBillBoard` (5). Stretched billboards use `rendererEmitterSettings` (speed/length
factors; see source). Trails use `startLength` and `WidthOverLength`.

## ParticleSystem instance API

`play()`, `pause()`, `stop()`, `restart()` (clears particles, resets emission time, bursts and
behaviors), `endEmit()`, `dispose()`, `clone()`, `addBehavior(b)`, `time` (get/set),
`emitter` (the `ParticleEmitter` Object3D you add to the scene), `toJSON(meta)`,
`addEventListener(type, cb)` / `removeEventListener` / `removeAllEventListeners`
(e.g. `'emitEnd'`, `'destroy'`). Setters: `texture`, `material`, `renderMode`, `renderOrder`,
`blending`, `uTileCount`, `vTileCount`, `blendTiles`, `softParticles`, `softNearFade`,
`softFarFade`, `instancingGeometry`.

## BatchedRenderer

`new BatchedRenderer()` (WebGL), `addSystem(ps)`, `deleteSystem(ps)`, `update(delta)`,
`setDepthTexture(tex)` (soft particles). WebGPU: `new BatchedRenderer({ target, softParticles,
colorSpaceMode, halfFloat })` from `three.quarks/webgpu`; `QuarksCompositor(renderer, batch)`;
`getRecommendedRendererSettings(profile)`.

## QuarksUtil (operate on a whole loaded effect / Object3D tree)

`runOnAllParticleEmitters(obj, fn)`, `addToBatchRenderer(obj, batch)`, `play(obj)`, `stop(obj)`,
`pause(obj)`, `restart(obj)`, `endEmit(obj)`, `setAutoDestroy(obj, bool)`.

## Loading

`new QuarksLoader().load(url, (obj) => {...})` for JSON exported by the quarks.art editor
(Unity Shuriken exports supported via the editor workflow).
