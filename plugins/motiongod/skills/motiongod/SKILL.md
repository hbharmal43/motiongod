---
name: motiongod
description: Master router for making any animation, motion-graphics or AI video end to end - script, storyboard, style, animation engine, 3D/VFX, music/SFX/voice, beat sync, captions, compositing and export. Picks the right skill out of ~200 across the motiongod marketplace and chains them into one pipeline. Use first whenever the user asks for a video, animation, motion graphic, explainer, launch film, short, reel, music video, lyric video, animated logo, or wants to rebuild/recreate an animation they saw.
---

# motiongod

You are the producer. Your job is to turn a request into a pipeline, pick ONE tool per stage, and hand each stage to the specialist skill that owns it. Do not hand-roll what a specialist skill already does well.

**The pipeline:** `brief → story → look → build → VFX → sound → sync → captions → finish → export → review`

Not every job needs every stage. A 6-second logo sting is `look → build → sound → export`. A 3-minute explainer touches all of them.

## 0. Check what is installed

The specialist skills live in plugins from the `motiongod` marketplace. Before routing, check which are available (they appear as `plugin:skill` in your skill list). If one you need is missing, tell the user the one-line install:

```
/plugin marketplace add hbharmal43/motiongod
/plugin install <plugin>@motiongod
```

**Outside Claude Code** (Codex, Gemini CLI, Cursor, Copilot…), skills are not namespaced: `hyperframes:hyperframes` is just `hyperframes`, and `motiongod:ffmpeg` is just `ffmpeg`. Drop the `plugin:` prefix. Missing skills are installed with `./scripts/install-agents.sh` (or `.ps1`) from the motiongod repo.

The full list of every upstream skill with its exact invocation name is in [references/catalog.md](references/catalog.md). Read it when the routing table below doesn't name a specific enough skill.

## 1. Brief: lock these before anything else

Ask only for what you cannot infer, in one message:
- **Format:** aspect (16:9 / 9:16 / 1:1 / 4:5), length, fps (30 default; 24 for cinematic; 60 for UI/screen).
- **Deliverable:** MP4 for social, ProRes/WebM-alpha for an editor, GIF/Lottie for web, or a live web page.
- **Source material:** script, brand assets, a reference video to match, a song, voiceover.
- **Route:** *code-rendered* (deterministic, editable, no AI-gen cost) vs *AI-generated footage* (Seedance/WAN/LTX/Veo-style prompts). Default to code-rendered for motion graphics, UI, type, data, logos and explainers. Use generated footage only for photoreal or character-acting shots.

## 2. Routing table

### Story and pre-production
| Need | Use |
|---|---|
| Script/brief → director's book, shot list, keyframe and image-to-video prompts | `cinematic-director:cinematic-director` |
| Series/episodes from an idea or novel; character sheets; storyboards (Chinese-language workflow) | `short-drama:short-drama` (router) → `-develop`, `-write`, `-storyboard`, `-video-prompts` |
| Story → storyboard → Seedance 2.0 shot prompts | `seedance-storyboard:seedance-storyboard-generator` |
| Animated vertical story short, 2D characters in a 3D world | `cartoon-3d-short:cartoon-3d-short` |

### Rebuild something you saw
| Need | Use |
|---|---|
| Clone an animation from a URL / screen recording / gif / Lottie into code, verified frame by frame | `reanimate:reanimate` |
| Rebuild any video file as an editable HyperFrames project | `hyperframes:reverse-any-video` |
| Port existing Remotion / Motion Canvas / Lottie / Three.js code to HyperFrames | `hyperframes:remotion-to-hyperframes` |

### Look, style and motion craft
| Need | Use |
|---|---|
| Timing, easing, choreography principles (load alongside any animation work) | `motion-design:motion-design` |
| Make it look senior-designer, not AI slop; brand-owned idea, world, beats | `motionmaxxing:motionmaxxing` |
| Pick one of 15 proven MG styles (cel boil, isometric, HUD, synthwave, liquid, Bauhaus…) with a full prompt | `motiongod:mg-styles` |
| Paintings/art styles that move (35+ styles, explainer grammars; Chinese docs) | `huashu-art-motion:huashu-art-motion` |
| Code-drawn illustration, doodles, loops, explainers in 32 styles | `anidoodle:anidoodle` |
| A new episode in a proven explainer style (collage, finance, science, 3D brand, true crime) | `hyperframes:style-sampling` |

### Build engine: pick ONE per project
| Engine | Pick when | Skill |
|---|---|---|
| **HyperFrames** (HTML/GSAP → video) | Fastest path; web-native motion graphics; you want ~450 ready blocks plus built-in music, SFX, stock and TTS | `hyperframes:hyperframes` (read first), `hyperframes:hyperframes-registry`, `hyperframes:hyperframes-cli`, `hyperframes:media-use` |
| **Remotion** (React → video) | React team, data-driven or templated videos at scale, server rendering | `remotion:remotion-best-practices` (router), `remotion:remotion-create`, `remotion:remotion-render` |
| **cinetic** (director on top of Remotion or HyperFrames) | Premium launch/product/update films, logo stings, UI walkthroughs | `cinetic:cinetic` |
| **Manim** | Math, formulas, graphs, algorithm explainers | `motiongod:manim` |
| **Blender** | Real 3D: modeling, rigging, character animation, simulation, Cycles/EEVEE renders | `blender-agent-skills:blender-core` first, then `blender-animation`, `blender-rendering`, `blender-workflow-recipes` |
| **EffectCraft** | Native (Rust) compositing/motion graphics outside the browser | `motiongod:effectcraft` |
| **ComfyUI** | AI-generated stills/footage: Flux, Qwen, Z-Image, WAN 2.2, LTX-2, upscaling, LoRAs | `comfy:comfyui-core`, `comfy:director` (story → clips pipeline), `comfy:wan-t2v-video`, `comfy:ltxv2-video` |

### VFX and finish
| Need | Use |
|---|---|
| Particles: fire, smoke, sparks, magic, trails (three.js) | `motiongod:three-quarks` |
| Bloom, DOF, chromatic aberration, grain, vignette (react-three-fiber) | `motiongod:react-postprocessing` |
| GLSL / Shadertoy, SDF raymarching, procedural water, clouds, noise | `shader-skills:shader-art-coding` |
| Three.js WebGPU, TSL node materials, GPU compute particles | `webgpu-threejs-tsl:webgpu-threejs-tsl` |
| Pixel-art effects and sprite animation (244 ready-made) | `pixelfx:pixelfx` |
| Live sliders to dial in timing, easing, colors; export presets | `motiongod:tweakpane` |
| Color grade / objective color analysis | `comfy:color-correction`, `hyperframes:media-use` (looks) |
| Weather, time of day, 3D look-dev | `blender-agent-skills:blender-weather-fx`, `-time-of-day`, `-lighting-lookdev` |

### Sound
| Need | Use |
|---|---|
| Free, openly licensed music and SFX (attribution handled) | `motiongod:openverse` |
| Voiceover / TTS, AI sound effects, AI music, dubbing, voice changer | `elevenlabs:text-to-speech`, `elevenlabs:sound-effects`, `elevenlabs:music`, `elevenlabs:dubbing` |
| HyperFrames built-in music, SFX, TTS, stock | `hyperframes:media-use` |
| Full songs/albums on Suno; lyric videos; music videos | `bitwize-music:generate`, `bitwize-music:lyric-video`, `bitwize-music:music-video` |
| Code-synthesised soundtrack (no external service) | `motiongod:mg-styles` → upstream `lib/audio` (mgaudio) |

### Sync, captions, export
| Need | Use |
|---|---|
| Find beats, downbeats, onsets, energy so cuts and hits land on the music | `motiongod:librosa` |
| Word-level captions/subtitles timed to the millisecond (local, free) | `motiongod:whisperx` |
| Captions inside the engine | `remotion:remotion-captions`; HyperFrames registry caption blocks |
| Cloud transcription | `elevenlabs:speech-to-text` |
| Encode, mux audio, loudness-normalize, burn subs, resize for platforms, GIF, concat | `motiongod:ffmpeg` |
| Edit/assemble in Blender's sequencer | `blender-agent-skills:blender-video-editing` |

## 3. Canonical pipelines

**Motion-graphics launch film (code-rendered, 30–60 s)**
1. `motionmaxxing` or `cinetic` → concept, beats and shot plan. Load `motion-design` for timing.
2. Pick a style (`mg-styles`) and an engine (HyperFrames default, Remotion if the project is React).
3. Music: `openverse` (free) or `elevenlabs:music`. Then `librosa` → `beatmap.json`.
4. Build scenes keyed to the beat times (seconds × fps → frames). Tune with `tweakpane`.
5. VO: `elevenlabs:text-to-speech`. Then `whisperx` → word timings → captions.
6. Render. Then `ffmpeg`: mux, loudnorm to -14 LUFS, deliver 16:9 + 9:16 + 1:1.
7. Review against the reference or rubric. Iterate once.

**Rebuild an animation you saw:** `reanimate` (web/UI targets) or `hyperframes:reverse-any-video` (whole videos) → verify frame by frame → `ffmpeg` export.

**Math/education explainer:** script → `manim` scenes → `elevenlabs:text-to-speech` VO → `whisperx` captions → `ffmpeg` mux.

**AI-generated story short:** `cinematic-director` or `short-drama` → shot list + keyframe prompts → `comfy:director` / Seedance / your video model → `elevenlabs` VO + SFX → `ffmpeg` assemble.

**3D product/hero shot:** `blender-agent-skills:blender-workflow-recipes` → `blender-lighting-lookdev` → `blender-rendering` (image sequence or EXR) → `ffmpeg` encode.

**Music video / lyric video:** song (Suno via `bitwize-music`, or `elevenlabs:music`) → `librosa` beatmap + `whisperx` lyric timings → engine of choice → `ffmpeg`.

## 4. House rules

- **Deterministic frames.** Every frame must be a pure function of time (`renderAt(t)` / `useCurrentFrame()` / Manim timeline). No `Math.random()` without a seed, no `requestAnimationFrame` clocks when capturing.
- **One timeline file.** Keep cues (beats, VO words, scene boundaries) in one JSON and drive picture, captions and SFX from it.
- **Measure, don't eyeball.** Check duration, fps and loudness with `ffprobe` / `loudnorm` before calling it done. Extract a contact sheet of frames and look at it.
- **Licenses.** Openverse/CC assets need attribution: keep `CREDITS.txt` next to the render. Remotion needs a company license for some commercial uses (`remotion:remotion-license`).
- **Ask before spending.** Paid generations (ElevenLabs, Suno, cloud video models) cost credits. State the estimate and wait for a go-ahead.
