# motiongod

**One repo for everything an AI agent needs to make animation, motion graphics and video:** storyboard → style → animate → VFX → sound → beat-sync → captions → export.

It bundles **20 upstream skill packs (192 skills)** plus **11 original skills**, including a master `motiongod` router that picks the right tool for every stage. It works with Claude Code, Codex, Gemini CLI, Cursor, Copilot and any agent that reads `SKILL.md`.

```
script → storyboard → look → build → VFX → sound → sync → captions → export → review
```

---

## Install

### Option A: Claude Code plugin marketplace (recommended)

```bash
/plugin marketplace add hbharmal43/motiongod
/plugin install motiongod@motiongod        # director + 10 skills + the 7 essential packs
/plugin install motiongod-all@motiongod    # optional: everything (all 20 plugins)
```

See [How to use](#how-to-use) for what each bundle contains. The scripts `./scripts/install-all.sh` / `./scripts/install-all.ps1` do the same from a terminal (`claude plugin …`).

Each upstream plugin is pinned to a known-good commit. Skills are namespaced (`/hyperframes:hyperframes`, `/remotion:remotion-create`…), so identical names never collide.

### Option B: clone everything locally

```bash
git clone --recursive --shallow-submodules https://github.com/hbharmal43/motiongod
# or pick only the sources you want:
git clone https://github.com/hbharmal43/motiongod && cd motiongod
git submodule update --init --depth 1 vendor/hyperframes vendor/reanimate
```

All 20 upstream repos live in `vendor/` as git submodules. Two of them are large because they ship demo media: `mg-styles-15` (~570 MB) and `hyperframes` (~560 MB).

### Option C: Codex, Gemini CLI, Cursor, Copilot, OpenCode, Goose, Amp

The skills use the open [Agent Skills](https://agentskills.io) `SKILL.md` format, so they work in any agent that supports it. All of these agents read the shared `~/.agents/skills` folder. The installer copies the skills there:

```bash
git clone https://github.com/hbharmal43/motiongod && cd motiongod

./scripts/install-agents.sh            # macOS / Linux: motiongod + 7 essential packs
./scripts/install-agents.ps1           # Windows PowerShell
```

| Flag (`.sh` / `.ps1`) | Effect |
|---|---|
| `--all` / `-All` | Every pack (~200 skills) |
| `--core` / `-Core` | Only the 11 motiongod skills |
| `--project` / `-Project` | Install into `./.agents/skills` (this project only) |
| `--dest DIR` / `-Dest DIR` | Any folder, e.g. `~/.gemini/skills` |
| `--force` / `-Force` | Overwrite skills that already exist |

Then restart the agent and ask for a video the same way. Gemini CLI can also install straight from GitHub:

```bash
gemini skills install https://github.com/hbharmal43/motiongod.git --path plugins/motiongod/skills
```

> Unlike Claude Code plugins, these agents don't namespace skills. If two packs ship a skill with the same name (e.g. `sound-effects`), the first one installed wins. Use `--force` to replace it.

### Option D: Claude Code without the plugin system

```bash
./scripts/install-agents.sh --dest ~/.claude/skills
```

---

## How to use

**1. Add the marketplace, then pick a bundle.** Plugins install at user level, so they work in every project.

```
/plugin marketplace add hbharmal43/motiongod

/plugin install motiongod@motiongod        # recommended: director + essentials
# optional, everything: all 20 packs, ~200 skills
/plugin install motiongod-all@motiongod

/reload-plugins
```

| Install | You get |
|---|---|
| `motiongod` | The director/router + 10 library skills (Manim, FFmpeg, librosa, WhisperX, Openverse…), **and it auto-installs** HyperFrames, Remotion, cinetic, motion-design, motionmaxxing, reanimate, ElevenLabs |
| `motiongod-all` | Every pack in this marketplace, including Blender, ComfyUI, shaders, Suno music, and the story/drama packs |
| `<any pack>` | One pack on its own, e.g. `/plugin install blender-agent-skills@motiongod` |

> Adding the marketplace only makes the plugins available. A bundle installs its plugins for you. Uninstalling a bundle leaves them in place; run `claude plugin prune` to remove the ones nothing needs anymore.

**2. Add anything else à la carte** whenever a job needs it, e.g. `/plugin install comfy@motiongod`.

**3. Ask in plain words.** No command is needed, because Claude picks up `motiongod` from its description:

> "Make a 30-second 9:16 launch video for my app, synthwave style, with music and captions"

It asks about format, length and deliverable. Then it picks a style and an engine, finds music (Openverse) and maps its beats (librosa), builds the scenes on those beats, adds a voiceover and word-timed captions (WhisperX), and exports to MP4 (FFmpeg). To force it, type `/motiongod:motiongod <your request>`.

**More prompts to try**

| Prompt | Routes to |
|---|---|
| "Rebuild the hero animation on stripe.com in my project" | `reanimate` |
| "Explain the Pythagorean theorem as a 45-second Manim video with voiceover" | `manim` + `elevenlabs` + `whisperx` |
| "Turn this script into a shot list and keyframe prompts" | `cinematic-director` |
| "Make a 3D product turntable of my logo in Blender" | `blender-agent-skills` |
| "Make a lyric video for this song, cuts on the beat" | `librosa` + `whisperx` + engine |

**What your machine needs** depends on the engine:

| For | Install |
|---|---|
| Code-rendered video (HyperFrames, Remotion, cinetic, mg-styles) | Node 20+, Chrome/Chromium, ffmpeg |
| Manim, librosa, WhisperX scripts | Python 3.10+ (WhisperX benefits from an NVIDIA GPU) |
| 3D | Blender |
| AI generation | ComfyUI (local GPU) |
| Voice, SFX, music | ElevenLabs API key or Suno account. Skills ask before spending credits. |

---

## Start here

Ask your agent for a video. The **`motiongod`** skill loads first, locks the brief (aspect, length, fps, deliverable), picks one engine, and routes each stage to its specialist. See [`plugins/motiongod/skills/motiongod/SKILL.md`](plugins/motiongod/skills/motiongod/SKILL.md). Every one of the 192 upstream skills is indexed in [`references/catalog.md`](plugins/motiongod/skills/motiongod/references/catalog.md).

---

## What's inside

### Original skills (`motiongod` plugin)

| Skill | What it does |
|---|---|
| `motiongod` | Master router: brief → pipeline → right skill for each stage |
| `mg-styles` | 15 proven motion styles with one-shot prompts, rubric, render harness |
| `manim` | Formulas, graphs and math explainers as smooth animation |
| `ffmpeg` | Encode, mux, loudness-normalize, burn captions, resize, GIF, concat |
| `librosa` | Beats, downbeats, onsets, energy → `beatmap.json` so motion hits the music |
| `whisperx` | Word-level captions → SRT, ASS karaoke, words JSON |
| `openverse` | Free, openly licensed music, SFX and images, with auto attribution |
| `three-quarks` | Particle VFX for three.js: fire, smoke, sparks, trails |
| `react-postprocessing` | Bloom, DOF, chromatic aberration, grain for react-three-fiber |
| `tweakpane` | Live sliders for timing, easing and color; export presets |
| `effectcraft` | Rust-native motion graphics and compositing |

### Upstream skill packs

| Stage | Plugin | Source | Skills | License |
|---|---|---|---|---|
| Story | `cinematic-director` | [wuwangzhang1216/DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL) | 1 | MIT |
| Story | `short-drama` | [zenstory-ai/drama-skills](https://github.com/zenstory-ai/drama-skills) | 12 | MIT |
| Story | `seedance-storyboard` | [liangdabiao/Seedance2-Storyboard-Generator](https://github.com/liangdabiao/Seedance2-Storyboard-Generator) | 1 | none † |
| Rebuild | `reanimate` | [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) | 1 | MIT |
| Craft | `motion-design` | [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | 1 | MIT |
| Craft | `motionmaxxing` | [Tejashmakwana/motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | 1 | Apache-2.0 |
| Style | *(indexed by `mg-styles`)* | [Vincentwei1021/mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) | n/a | MIT |
| Style | `huashu-art-motion` | [alchaincyf/huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) | 1 | MIT |
| Style | `anidoodle` | [alexgreensh/anidoodle](https://github.com/alexgreensh/anidoodle) | 1 | Apache-2.0 |
| Engine | `hyperframes` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 9 | Apache-2.0 |
| Engine | `remotion` | [remotion-dev/skills](https://github.com/remotion-dev/skills) | 14 | none † |
| Engine | `cinetic` | [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) | 1 | MIT |
| Engine | `cartoon-3d-short` | [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | 1 | MIT |
| 3D | `blender-agent-skills` | [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 28 | MIT |
| Gen-AI | `comfy` | [artokun/comfyui-mcp](https://github.com/artokun/comfyui-mcp) | 42 | MIT |
| VFX | `pixelfx` | [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) | 1 | MIT |
| VFX | `shader-skills` | [gokayfem/shader-skills](https://github.com/gokayfem/shader-skills) | 1 | MIT |
| VFX | `webgpu-threejs-tsl` | [dgreenheck/webgpu-claude-skill](https://github.com/dgreenheck/webgpu-claude-skill) | 1 | none † |
| Sound | `elevenlabs` | [elevenlabs/skills](https://github.com/elevenlabs/skills) | 12 | MIT |
| Sound | `bitwize-music` | [bitwize-music-studio/claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills) | 63 | CC0-1.0 |

† No license published upstream. This repo only **links** to those repos (as a submodule and a marketplace pointer) and does not copy their files. All rights stay with their authors.

### Libraries covered by the original skills

[Manim](https://github.com/ManimCommunity/manim) · [FFmpeg](https://github.com/FFmpeg/FFmpeg) · [librosa](https://github.com/librosa/librosa) · [WhisperX](https://github.com/m-bain/whisperX) · [Openverse API](https://api.openverse.org/v1/) · [three.quarks](https://github.com/Alchemist0823/three.quarks) · [react-postprocessing](https://github.com/pmndrs/react-postprocessing) · [Tweakpane](https://github.com/cocopon/tweakpane) · [EffectCraft](https://github.com/storytold/effectcraft)

These are installed from pip/npm/your package manager, not vendored.

---

## Repo layout

```
.claude-plugin/marketplace.json   # one marketplace: 20 plugins + 1 bundle, commit-pinned
plugins/motiongod/             # original skills (router + 10 reference skills)
plugins/motiongod-all/            # bundle plugin: installs every pack
vendor/                           # 20 upstream repos as shallow git submodules
scripts/install-all.{sh,ps1}      # Claude Code: install every plugin in one go
scripts/install-agents.{sh,ps1}   # Codex / Gemini / Cursor / Copilot: copy skills to ~/.agents/skills
scripts/update-pins.sh            # bump submodules + marketplace SHAs to latest upstream
```

## Updating upstream

```bash
./scripts/update-pins.sh     # pulls latest upstream, rewrites the SHAs in marketplace.json
git diff                     # review, then commit
```

## Credits

All upstream skills belong to their authors. See [THIRD_PARTY.md](THIRD_PARTY.md). Original content in this repo is MIT-licensed ([LICENSE](LICENSE)).
