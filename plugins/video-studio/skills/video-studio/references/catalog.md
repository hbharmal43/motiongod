# Full skill catalog

Auto-generated from the pinned upstream commits in `vendor/`. Invoke as `/plugin:skill` once the plugin is installed from the `claude-video-skills` marketplace.
**192 upstream skills** across 19 plugins.


## Cinematic Director — `cinematic-director`

| Skill | What it does |
|---|---|
| `cinematic-director:cinematic-director` | Acts as a director and previs supervisor for film, video, and AI filmmaking. Turns scripts, prose, briefs, or existing image and video assets into production deliverables — subtext breakdown, beat sheet, director's book, blocking and staging, shot list… |

## Drama Skills (zh) — `short-drama`

| Skill | What it does |
|---|---|
| `short-drama:short-drama-assets` | 从短剧剧本拆解并维护人物、造型、场景、道具、角色声线设定及跨场连戏锁，写入《视觉设定.md》。用于“拆角色/场景/道具”“做视觉设定”“判断沿用或新造型”“更新造型状态与声线”；不写图片或视频提示词，不负责跨文档审查或媒体生成。 |
| `short-drama:short-drama-breakdown` | 拆解对标短剧或漫剧成片，测量集长、镜长、对白密度与留钩节奏，提炼可借鉴手法并与本项目同尺比对；也支持将成片反推为标准剧本与制作文档。用户提供视频/字幕说“拆解/对标这部剧”“把视频反推成剧本”时使用；不直接修改原创项目文档。 |
| `short-drama:short-drama-develop` | 将短剧/漫剧点子、梗概、已拆解的原著材料或多集完整剧本整理为改编方案、立项简报、导演阐述、核心冲突设定与分集大纲。用户说“开发短剧”“做故事设定/分集规划”“写导演阐述”“从多集剧本补分集大纲”时使用；不含长篇拆书、项目配置或单集写作。 |
| `short-drama:short-drama-edit` | 将已生成的短剧镜头与配音剪成成片，编写剪辑单并完成渲染验收。用于“剪成成片/套剪”“加字幕/画面文字”“统一响度”“调整成片剪辑节奏、配乐/字幕混音与渲染导出”或导出精修素材；需补素材或改故事时转回上游阶段。 |
| `short-drama:short-drama-image-prompts` | 为角色/场景/道具设定图、视觉定调测试图、状态变化图、局部改图及需单出的首尾帧静图编写可直接复制的静态图片提示词，写入《图片提示词.md》。不负责项目级制作形态选型或 Lookdev 统筹、不拆视觉设定，也不直接调用外部模型出图。 |
| `short-drama:short-drama-novel-analyze` | 拆解长篇小说、连载网文或多章原著，完成章节索引、改编价值评估、情节提取、爽点与人物演进梳理及分集候选，移交 short-drama-develop 定改编方案。用户说“导入/拆这本小说”“分析原著”“先拆前N章”或给小说文件时使用；不写立项简报或剧本。 |
| `short-drama:short-drama-produce` | 在创作者明确确认后，单条或按批调用已配置接口执行图片、视频、配音或配乐生成并保存产物与运行记录。用于“生成图/视频/配音/音乐”“开始跑图/跑视频”“把定稿提示词送去生成”；不写提示词、不改台词，不把预览或定稿当扣费确认。 |
| `short-drama:short-drama-review` | 独立审查短剧原著拆解、对标拆解、大纲、剧本、视觉设定、提示词、分镜、剪辑单及已生成素材与成片，负责跨场/跨镜连戏核查（轴线、站位、视线、持物、状态与接缝）及出片问题归因。只输出审查问题单、结论与返修要求，不直接改原稿或调用生成。 |
| `short-drama:short-drama-storyboard` | 把短剧剧本和视觉设定拆成切镜有据、调度清晰并带首尾帧提示词的分镜，或快速草拟单场镜头与首帧提示词。用于拆分镜、设计镜头表、重头戏场面调度、比选分镜拍法、编写首帧或尾帧提示词；不生成媒体，不做独立连戏审查。 |
| `short-drama:short-drama-video-prompts` | 把短剧分镜和首帧写成可直接复制的视频提示词，也可独立起草视频动作或成片配乐/主题曲提示词。用于文生/图生视频动作、人物表演、运镜、口型、环境动态、镜头时长与配乐提示词编写；不调生成接口、不写歌词、不改分镜起止状态。 |
| `short-drama:short-drama-write` | 编写、修订或格式化可拍摄的短剧与漫剧单集 Markdown 剧本（保留作者原文与口吻）。用户说“写/改一集剧本”“把大纲写成剧本”“优化场景对白”“去 AI 味润色”“续写下一集”或整理现成剧本格式时使用；不负责大纲、视觉设定、分镜、提示词或终审。 |
| `short-drama:short-drama` | 创建或继续短剧、漫剧项目，处理全局配置、制作形态选型、视觉定调（Lookdev）统筹、跨环节路由、本地创作台（Dashboard）与交付打包。用于立项、改配置、看进度、启动创作台或导出打包；单一环节的写作、设定、提示词、分镜、剪辑与审查交由对应子技能。 |

## Seedance 2.0 Storyboard (zh) — `seedance-storyboard`

| Skill | What it does |
|---|---|
| `seedance-storyboard:seedance-storyboard-generator` | 专业的Seedance 2.0平台AI视频脚本和分镜生成器。当用户要求：(1) 将文章/故事转换为视频脚本，(2) 生成Seedance 2.0分镜提示词，(3) 规划多集AI视频系列，(4) 为GPT-Image-2、Seedream、Nano Banana Pro等图像模型创建角色/场景/道具生成提示词时使用。输入可以是完整的小说、文章或简短的故事大纲。输出包括标准脚本格式的完整剧本（△镜头描述+对白+OS/VO+闪回+字幕）、剧集分解、资产生成提示词和Seedance… |

## reanimate — `reanimate`

| Skill | What it does |
|---|---|
| `reanimate:reanimate` | Clone a section, widget, page or animation from any reference (a live website URL, a screen recording, an mp4/mov/webm, a gif, a Lottie file, a prototype export) frame by frame into the user's own codebase, then record the clone and verify it against the… |

## LottieFiles Motion Design — `motion-design`

| Skill | What it does |
|---|---|
| `motion-design:motion-design` | Applies motion design principles to create emotionally-driven, technically sound animations and transitions. Provides timing, easing, choreography, and Disney animation principles adapted for UI. Use when creating animations, transitions,… |

## motionmaxxing — `motionmaxxing`

| Skill | What it does |
|---|---|
| `motionmaxxing:motionmaxxing` | Direct and build professional motion-graphics films (launch videos, product promos, feature reveals, brand stings, kinetic-type pieces, social ads, CTAs) that read as made by a senior motion designer, not AI slop. Finds an idea only this brand could own… |

## cinetic — `cinetic`

| Skill | What it does |
|---|---|
| `cinetic:cinetic` | Direct, build and render premium motion films from code - launch films, update films ("vX is out"), product and feature videos, looping feature animations, logo stings, UI walkthroughs, teasers and promo clips. Use this whenever the user wants any video,… |

## HyperFrames (HeyGen) — `hyperframes`

| Skill | What it does |
|---|---|
| `hyperframes:figma` | Bring Figma into a HyperFrames video - rendered assets, brand tokens, components, storyboard frames as reconstructed motion (frames read as states, not slides), shaders and connector-assisted motion. Use when the person asks to use a Figma design, frame,… |
| `hyperframes:hyperframes-cli` | HyperFrames CLI - scaffold, check frames, edit timelines, preview, render, share and project history; read JSON and recover from failures. |
| `hyperframes:hyperframes-registry` | About 450 ready-made HyperFrames blocks and components installed as editable source - transitions, overlays, titles, kinetic type, captions, charts, map overlays, 3D, camera moves. Use it before hand-building any named visual (CRT scanlines, glitch, film… |
| `hyperframes:hyperframes` | Read first to make, edit, animate or render any video with HyperFrames (HTML rendered to video), including launch films, explainers, music videos, charts, maps, vertical clips, title cards, captions and overlays. Holds the render contract, the work loop… |
| `hyperframes:media-use` | Get or make any media for a HyperFrames video - music, sound effects, images, icons, logos, voiceover, avatar and generated video, transcripts, cutouts, colour grades and looks - with HeyGen or free local tools, and mix placed audio. Also for footage that… |
| `hyperframes:remotion-to-hyperframes` | Bring existing video code or footage into HyperFrames and verify it frame by frame against the original - Remotion first, also Motion Canvas, Lottie, Three.js, p5.js, canvas or plain HTML/CSS animation, or renders from Manim, After Effects or Blender. Use… |
| `hyperframes:reverse-any-video` | Rebuild any video file as an editable HyperFrames project - motion graphics, talking heads, live action or AI-generated footage - checked against the original frame by frame. Use to reverse, recreate, remake, replicate or copy a video, or 「复刻这个视频」「照着这个视频做一个」. |
| `hyperframes:slideshow` | Build a HyperFrames slideshow to present live - slides, fragment reveals, branching hotspots and presenter mode with speaker notes, served by `hyperframes present` - or turn an existing page into one. Use when the person wants a deck or presentation rather… |
| `hyperframes:style-sampling` | Make a new episode in a proven video style - Collage Explainer, Finance Explainer, Animated Science Explainer, 3D Brand Explainer, 3D True Crime - on the person's topic. Use for "an episode of", "in the style of", "sample this style", 「用这个风格做一集」. One video… |

## Remotion (official) — `remotion`

| Skill | What it does |
|---|---|
| `remotion:remotion-best-practices` | Router for all Remotion skills |
| `remotion:remotion-captions` | Transcribing, displaying and animating captions |
| `remotion:remotion-create` | Create a new Remotion video |
| `remotion:remotion-docs` | Search Remotion documentation |
| `remotion:remotion-elements` | Installs Elements, reusable video components such as titles, backgrounds, charts and caption styles, into a Remotion project with `npx remotion elements use`. Registers Element libraries in Remotion Studio with `npx remotion elements add-library`. Use when… |
| `remotion:remotion-interactivity` | Structures Remotion markup so layers, timing and styles are editable in Remotion Studio. Use when writing a new composition or restructuring existing markup. |
| `remotion:remotion-license` | Find Remotion license information, FAQs, terms, and where to buy a license. |
| `remotion:remotion-maps` | Remotion Map animation knowledge |
| `remotion:remotion-markup` | Content, animation and effects best practices |
| `remotion:remotion-multimedia` | Interacting with Mediabunny |
| `remotion:remotion-render` | Export a Remotion video, still image, or editable OpenTimelineIO timeline |
| `remotion:remotion-saas` | Build an app with Remotion |
| `remotion:remotion-studio` | Preview a Remotion video |
| `remotion:remotion-upgrade` | Upgrade Remotion, and related packages |

## Claude Animated Shorts — `cartoon-3d-short`

| Skill | What it does |
|---|---|
| `cartoon-3d-short:cartoon-3d-short` | Make a ~55-70 s vertical cartoon story short in the "2D characters in a colourful 3D world" style (flat bean-head cartoon cards with ink outlines, painted 3D town/world with black ink lines, saturated sky, depth-of-field backgrounds, gliding cameras, voice… |

## anidoodle — `anidoodle`

| Skill | What it does |
|---|---|
| `anidoodle:anidoodle` | Code-drawn stills, films, 3D motion graphics, explainers and web animations in 32 styles, with scores, narration and subtitles. Use when asked for an illustration, animation, video or drawing lesson. |

## huashu-art-motion (zh) — `huashu-art-motion`

| Skill | What it does |
|---|---|
| `huashu-art-motion:huashu-art-motion` | 艺术与视频动画：拆解复刻动画；36种既有实做风格＋16种可迁移研究配方；9种解说动画语法，8种可按口播参数渲片段；含口播整片参考代码及框景检查；人用AI生帧；可选已有录音、系统声音与语音复刻，按需配置。 |

## PixelFX — `pixelfx`

| Skill | What it does |
|---|---|
| `pixelfx:pixelfx` | Make pixel art effects and sprite animations in code with the pixelfx library, which has 244 ready-made ones, acted out by a character who winds up, freezes on contact and recovers (fire, explosions, water, ice, lightning, sci-fi, melee, impacts,… |

## Shader Skills — `shader-skills`

| Skill | What it does |
|---|---|
| `shader-skills:shader-art-coding` | Writes, debugs, and art-directs procedural GLSL fragment shaders (Shadertoy mainImage, WebGL2 / GLSL ES 3.00): SDF raymarching, procedural buildings/cities, 2D distance-field graphics, noise / fBm / domain warping, terrain, ocean/coastal water optics,… |

## WebGPU / Three.js TSL — `webgpu-threejs-tsl`

| Skill | What it does |
|---|---|
| `webgpu-threejs-tsl:webgpu-threejs-tsl` | Comprehensive guide for developing WebGPU-enabled Three.js applications using TSL (Three.js Shading Language). Covers WebGPU renderer setup, TSL syntax and node materials, compute shaders, post-processing effects, and WGSL integration. Use this skill when… |

## Blender Skills — `blender-agent-skills`

| Skill | What it does |
|---|---|
| `blender-agent-skills:blender-addon-development` | Write Blender 5.3 add-ons as extensions - blender_manifest.toml, operators/panels/menus/property groups/preferences, bpy.props rules after 5.0, undo/redo, modal and timer patterns, gpu drawing (no bgl), bundling Python wheels, CLI validate/build/install,… |
| `blender-agent-skills:blender-animation` | Animation in Blender 5.3 - slotted/layered actions and the channelbag API, Python keyframing, F-curves, game loops with pop/hitch checks, NLA clips, pose library, mocap/BVH/Mixamo retargeting with auto bone maps, baking control rigs to export skeletons,… |
| `blender-agent-skills:blender-asset-qa` | Mandatory review gate for any mesh or asset created or edited in Blender. Detects z-fighting, floating/detached parts, inverted or inconsistent normals, non-manifold/open geometry, degenerate faces, duplicate verts, n-gons, unapplied scale, UV problems,… |
| `blender-agent-skills:blender-character-rigging` | Character rigging in Blender 5.3 - Rigify metarig fit/generate, bone naming/roll/collections, DEF/MCH/control layers, IK/FK, robust skinning (heat + proxy fallback), weight-painting rules, correctives, engine game skeletons (Unity, Unreal, Roblox R15), rig… |
| `blender-agent-skills:blender-clothing` | Game clothing in Blender 5.3 - garments from body regions (ease offset, thickness), skin-weight transfer, hiding covered body faces, cloth-sim draping for folds, body-morph shape keys on garments, layered clothing, pose-aware poke-through checks,… |
| `blender-agent-skills:blender-core` | Foundation for any Blender 5.2+ task an agent drives - running bpy via MCP (live) or headless CLI, context overrides, locale-safe node lookup, enum discovery, 5.x API changes, verification. Use first for any Blender, bpy, .blend or 3D-asset request; routes… |
| `blender-agent-skills:blender-environment-kits` | Game environments in Blender 5.3 - terrain from noise or heightmaps (erosion, terraces, play areas, slope/height materials, 16-bit heightmaps + splat maps for UE/Unity), biome scatter by slope/height/mask with Poisson spacing, modular kit metrics and… |
| `blender-agent-skills:blender-export-pipelines` | Export from Blender 5.3 with verified presets - Roblox (FBX/glTF, cages, R15, SurfaceAppearance), Unity (FBX, Humanoid), Unreal (FBX skeletal, Nanite, UCX), Godot/web (GLB, meshopt/Draco, WebP), USD. Scale/axes, smoothing, tangents, leaf bones, clips,… |
| `blender-agent-skills:blender-facial-shapekeys` | Facial rigs and shape keys in Blender 5.3 - ARKit 52 blendshapes, visemes for lip-sync, sculpting expressions, splitting symmetric shapes into Left/Right, mirroring, corrective and combination shapes, drivers and control rigs, bone+blendshape hybrids,… |
| `blender-agent-skills:blender-game-optimization` | Optimize Blender assets for real-time engines - triangle/material/texture/bone budgets per platform (mobile, Roblox, web, VR, console, PC), LOD chains, decimation modes, mesh cleanup, draw-call reduction (material merging, atlases, trim sheets),… |
| `blender-agent-skills:blender-geometry-nodes` | Geometry Nodes in Blender 5.3 - fields, domains, attributes, instancing, zones (simulation/repeat/for-each), closures/bundles, lists, SDF grids, node tools, baking, plus a JSON-to-node-tree builder and socket inspector. Use for scattering, procedural… |
| `blender-agent-skills:blender-hair-grooming` | Hair and fur in Blender 5.3 - hair curves on a surface, guides + interpolated children with the bundled hair node assets (clump, curl, noise, droop), density masks, Principled Hair BSDF (melanin), Curves Sculpt combing, 5.2 node Hair Dynamics, game hair… |
| `blender-agent-skills:blender-hardsurface-modeling` | Hard-surface and prop modeling in Blender 5.3 - blockout-to-detail flow, non-destructive modifier stacks (Mirror, Boolean Exact/Manifold, Bevel, Weighted Normal, Smooth by Angle), mid-poly vs subdivision vs high-to-low workflows, shading/custom normals,… |
| `blender-agent-skills:blender-lighting-lookdev` | Lighting, cameras and look-dev in Blender 5.3 - studio 3-point and product lighting, HDRI environments, sun/sky exteriors, interiors, light linking, physically based light units, camera focal lengths/composition/DOF, cyclorama backdrops, looping turntables… |
| `blender-agent-skills:blender-pbr-materials` | Physically based materials in Blender 5.3 - metal/roughness rules, Principled BSDF inputs, color spaces (sRGB vs Non-Color), measured albedo/F0 values, texture-set auto-wiring, ORM channel packing, DirectX vs OpenGL normals, alpha modes, displacement, view… |
| `blender-agent-skills:blender-pipeline-automation` | Automate Blender 5.3 at scale - headless CLI flags, batch convert/inventory/run-any-skill-script over folders of .blend/.fbx/.glb/.obj/.usd, sharding, bpy pip module, library linking, path management, render-farm and CI patterns. Use for batch jobs, format… |
| `blender-agent-skills:blender-rendering` | Render with Blender 5.3 Cycles/EEVEE/Workbench - quality presets, GPU setup, adaptive sampling, denoising, light paths, color management (AgX, Khronos PBR Neutral, ACES), PNG/EXR/MP4 output, passes, the 5.0 compositor API, CLI and multi-camera batch… |
| `blender-agent-skills:blender-retopology-uv` | Retopology and UVs in Blender 5.3 - auto retopo (Quadriflow, Decimate, planar), deformation edge flow, seams, unwrap (Angle Based, Minimum Stretch, Smart), pixel-margin packing, texel density measure/set, lightmap UV2, UDIMs, mirrored UVs. Use to turn… |
| `blender-agent-skills:blender-scene-setup` | Set up and audit Blender scenes the way studios do - units and real-world scale, collection layout, naming conventions (SM_/SK_/T_/M_), origins, linking vs appending, library overrides, asset libraries and catalogs, collection exporters, orphan/path… |
| `blender-agent-skills:blender-sculpting` | Sculpting in Blender 5.3 - base-to-detail workflow, voxel remesh, dyntopo, multires, 5.x brush types, masks/face sets, symmetry, plus headless-safe procedural ops for agents (remesh, symmetrize, multires, inflate, noise detail, smooth) and the… |
| `blender-agent-skills:blender-simulation` | Physics in Blender 5.3 - rigid bodies (density mass, shapes, bake to keys), classic cloth presets and pinning, new node-based Cloth/Hair Dynamics (XPBD, Collider, effectors), Mantaflow fluids, hair curves, GN simulation zones, headless baking. Use for… |
| `blender-agent-skills:blender-stylized-npr` | Stylized / NPR looks in Blender 5.3 - toon and cel shading (bands, shadow tint, rim, hard specular), anime faces with custom normals, inverted-hull outlines with smoothed outline normals for game engines, Line Art and Freestyle lines, Grease Pencil… |
| `blender-agent-skills:blender-texture-baking` | Bake texture maps in Blender 5.3 Cycles - high-to-low normal maps with cage/extrusion, AO, curvature, ID, thickness, base color/roughness/metallic from procedurals, ORM packing, OpenGL vs DirectX, margins, GPU baking, fixing skewing/waviness/seams. Use… |
| `blender-agent-skills:blender-texturing` | Texture authoring in Blender 5.3 - smart-material layers (edge wear, cavity grime, dust, rust, roughness breakup) from curvature/AO masks, z-fight-safe decal and sticker placement, trim sheets, tiling + vertex-color blends, texture painting, baking the… |
| `blender-agent-skills:blender-time-of-day` | Time of day and atmosphere in Blender 5.3 - measured sky + sun for dawn, morning, noon, golden hour, sunset, blue hour, overcast, night/moonlight with stars and city glow, exposure balance, height fog from visibility, god rays, Cycles vs EEVEE volumes,… |
| `blender-agent-skills:blender-video-editing` | Video in Blender 5.3 - Video Sequencer edits from Python (clips, image sequences, crossfades, titles, music fades, proxies, color management, H.264/AAC output) and motion tracking (feature detection, camera solve, scene orientation, tripod and plane… |
| `blender-agent-skills:blender-weather-fx` | Weather effects in Blender 5.3 - looping Geometry Nodes rain, snow, dust, ash and embers with ground hits and splashes, wet surfaces, puddles with animated ripples, wall streaks, snow cover (shader + real snow geometry), storm lightning with multi-stroke… |
| `blender-agent-skills:blender-workflow-recipes` | End-to-end Blender 5.3 playbooks chaining the blender-* skills with QA gates - game props (mid-poly, high-to-low), game characters (sculpt/AI mesh to rigged, animated export), Roblox props/accessories/avatars, AI or downloaded asset cleanup, procedural… |

## ComfyUI MCP — `comfy`

| Skill | What it does |
|---|---|
| `comfy:ai-toolkit-trainer` | Train custom LoRAs with ostris AI-Toolkit. Covers WAN 2.2/2.1 (people, styles, video motion) and Z-Image (Turbo & Base, low-VRAM image LoRAs). Use when the user wants to train a WAN or Z-Image LoRA; covers local + RunPod setup, dataset prep, key params,… |
| `comfy:anima-base` | Anime/illustration text-to-image (ANIMA 1.0, ~2B Cosmos DiT). Use for anime, manga, illustrated characters; accepts Danbooru tags + natural language; runs/trains on <6GB VRAM; includes anime inpainting via Anima-LLLite ControlNet |
| `comfy:anima-lora-trainer` | Train a custom anime LoRA on the ANIMA base model with Citron's local Gradio trainer (kohya sd-scripts), <6GB VRAM, character/style LoRAs; covers setup, dataset prep, training params, and using the result in the anima-base workflow |
| `comfy:civitai` | Discover Civitai models with the BUILT-IN download_model action:"search_civitai" and install/generate them locally. Find a checkpoint/LoRA/embedding on Civitai, download it into ComfyUI, and use its trigger words. Optionally pair the official Civitai MCP… |
| `comfy:color-correction` | Diagnose and fix video/image color OBJECTIVELY with the get_image (action:"analyze_color") tool (scopes/stats such as black/white points, contrast, saturation, clipping, cast) instead of eyeballing a contact sheet. Covers the "washed out" signature, why… |
| `comfy:comfyui-core` | Core ComfyUI knowledge covering workflow format, node types, pipeline patterns, and MCP tool usage |
| `comfy:comfyui-frontend-extensions` | Authoring ComfyUI v2 frontend extensions with @comfyorg/extension-api, covering defineNode/defineExtension/defineWidget, shell UI (sidebar tabs, commands, hotkeys), typed events, and handles. Use when writing or editing ComfyUI web-UI extension code… |
| `comfy:comfyui-launch-flags` | Pick the right ComfyUI startup flags for VRAM, attention, caching, and speed. The full decision matrix for OOM (--novram / --cache-none / --disable-smart-memory), shared-VRAM creep on Windows (--reserve-vram N), model-switching with big text encoders… |
| `comfy:comfyui-node-registry` | Authoring & publishing ComfyUI custom nodes to the Comfy Registry, covering node structure, pyproject.toml spec, comfy-cli publishing, and CI |
| `comfy:debug-render` | Debug a WRONG or imperfect render (not a hard error) by inspecting inputs and intermediate steps with run-to-node. Render one branch up to an output, preview-tap latents/masks/preprocessor maps, localize the first bad stage, then fix. Use when a final… |
| `comfy:director` | Full production pipeline covering story to scenes, Z-Image start frames, Qwen Edit end frames, WAN FLF video clips, ffmpeg concatenation |
| `comfy:ernie-image` | Build Baidu ERNIE-Image / ERNIE-Image-Turbo workflows, primarily TEXT-TO-IMAGE. Pick ERNIE when you need precise multilingual text rendering, posters/signage, manga/anime multi-panel layouts, or strong instruction following for complex multi-object scenes.… |
| `comfy:flux-txt2img` | Build Flux txt2img workflows with Flux.1 Dev (SRPO), Flux 2 Klein 9B, Turbo LoRAs, FluxGuidance, and DualCLIPLoader patterns |
| `comfy:ideogram-ultra` | Build Ideogram 4 (Ideogram Ultra) txt2img and img2img workflows with the local open-weights model, dual conditional/unconditional models with DualModelGuider, Qwen3-VL text encoder, and structured JSON ("compositional deconstruction") prompts for strong… |
| `comfy:installer-packs` | Use when installing a model family from an installer pack, or when building/deriving a new pack from an upstream installer or a workflow JSON. Explains the manifest-driven packs/ system and tells you to invite the user to contribute new packs back upstream. |
| `comfy:krea2-identity-edit` | Swap an OUTFIT or transfer CLOTHING onto a person LOCALLY, keeping their face, pose and background. Use for "put this jacket on her", "change his shirt", "clothes swap", "try on", "outfit transfer", "virtual try-on", "dress her in", "wear this outfit".… |
| `comfy:krea2-txt2img` | Build Krea 2 Turbo txt2img workflows with the native krea2 CLIPLoader, Qwen3-VL encoder, Qwen image VAE, 8-step turbo settings, and Ideogram-style JSON prompting |
| `comfy:local-llm-free` | Run the ComfyUI agent locally for FREE with no subscription, no API key, and fully offline, using our gemma4 models fine-tuned on the comfyui-mcp tool suite via Ollama. Use when the user asks about running locally, running for free, offline use, avoiding… |
| `comfy:lora-manager` | Author ComfyUI-LoRA-Manager nodes from the panel. Use when adding a LoRA Manager loader, stacker, prompt, or text node, or when panel_add_node refuses AUTOCOMPLETE_TEXT_LORAS / AUTOCOMPLETE_TEXT_PROMPT after waiting for a widget. |
| `comfy:ltx-director` | Drive the LTX Director (Timeline) node. Its Add Image/Text/Audio buttons are DOM-only and cannot be clicked by an agent; edit the hidden timeline_data JSON widget instead. Load when a workflow contains LTXDirector / LTXDirectorGuide /… |
| `comfy:ltxv2-video` | Build Lightricks LTX-2 / LTX-2.3 video workflows covering text-to-video, image-to-video, GGUF and bundled checkpoints, distilled model, camera control LoRAs, synchronized audio, two-stage upscaling, and swapping alternate/GGUF base models |
| `comfy:minimax-h3-video` | Build MiniMax H3 (Hailuo) local video workflows with native T2V/I2V/R2V nodes, Comfy-Org INT8 weights, turbo LoRAs for 8GB VRAM, 15-second stereo-audio clips, and the official MiniMax prompting guides (cite by link, do not copy). |
| `comfy:model-compatibility` | Model family compatibility matrix covering loaders, resolutions, samplers, CFG, VAE, ControlNet, and LoRA compatibility for SD 1.5, SDXL, Flux, SD3, and video models |
| `comfy:model-registry` | Curated download URLs and target directories, organized by family (Flux, WAN, LTX, Qwen, Z-Image, SD15/SDXL), for every model the comfyui-mcp skills reference, covering checkpoints, VAEs, text encoders, and LoRAs. Use when downloading models with… |
| `comfy:panel-node-pack-sync` | Keep the ComfyUI sidebar panel node-pack (comfyui-agent-panel) in step with the orchestrator after comfyui-mcp updates. Use this whenever the orchestrator was just updated (install_comfyui (action:"self_update"), npm i -g comfyui-mcp, a new version in the… |
| `comfy:panel-operations` | On-demand procedures for the ComfyUI sidebar panel agent that are too long to sit in the system prompt. Read it when a task lands in one of these areas. subgraph boundary rails and blueprint reuse, merging or composing workflows across tabs, pinning your… |
| `comfy:prompt-engineering` | ComfyUI prompt engineering knowledge covering CLIP text encoding syntax, weight modifiers, model-specific prompting strategies, and best practices |
| `comfy:qwen-image-edit` | Build Qwen Image Edit workflows covering model loading, conditioning, LoRAs, prompt patterns, and XY plot testing |
| `comfy:qwen-txt2img` | Build Qwen Image 2512 text-to-image workflows with QwenImageIntegratedKSampler, separate component loading, lightning LoRAs, and fine-tuned model variants |
| `comfy:report-bug` | Issue reporting is disabled during limited maintenance of comfyui-mcp and the local Agent Panel. When the user hits a defect, explain that no report will be filed and continue helping with the task. Do not call report_issue to file, draft a report, collect… |
| `comfy:rgthree` | Configure and author rgthree-comfy nodes — Fast Groups Bypasser/Muter (group toggles), Power Lora Loader, Context/Context Big, Seed, Any Switch. Use when a workflow contains rgthree nodes, when asked to add stage/section toggles or an A/B switch, when… |
| `comfy:train-character-lora` | Train a character/identity LoRA locally on FLUX.1-dev via the comfyui-mcp train_* tools (GPU Docker + ostris ai-toolkit). Use when the user wants to train a LoRA of a person/character from their photos on the local GPU. Covers dataset prep, launch,… |
| `comfy:triton-sageattention` | Install Triton + SageAttention to accelerate ComfyUI (the sageattn attention_mode and inductor torch.compile used by WanVideoWrapper / many video graphs). Windows-first (triton-windows + woct0rdho prebuilt SageAttention wheels matched to torch/CUDA/python… |
| `comfy:troubleshooting` | Common ComfyUI errors and fixes. OOM, missing nodes, dtype mismatches, black images, and debugging strategies |
| `comfy:video-extend` | Extend / continue a video temporally with Pusa 2.2 in ComfyUI. Temporal flowmatching (the flowmatch_pusa scheduler + WanVideoAddPusaNoise) on the WanVideoWrapper stack with WAN 2.2 T2V A14B (HIGH/LOW) models and the Pusa V1 LoRAs, conditioning on the… |
| `comfy:video-upscale` | Upscale and restore video in ComfyUI. Both the quick local path (per-frame ESRGAN like 4x_foolhardy_Remacri via ImageUpscaleWithModel + 4x→2x supersample, with its temporal-flicker tradeoff) and temporal-aware super-resolution (SeedVR2, the newer FlashVSR)… |
| `comfy:wan-flf-video` | Build WAN 2.2 First-Last-Frame video workflows. Native dual hi-lo (required), and WanVideoWrapper VACE approaches |
| `comfy:wan-multitalk` | Build WAN MultiTalk audio-driven talking-avatar / lip-sync video workflows. MeiGen-AI MultiTalk on WAN 2.1 14B I2V via kijai WanVideoWrapper (portrait + audio → lip-synced video) |
| `comfy:wan-scail-replacement` | SCAIL-2 in-video character replacement on WAN 2.1. WanSCAILToVideo + SCAIL2ColoredMask + SAM3, the reference-image framing→scale rule, and the tuning/compositing pitfalls |
| `comfy:wan-t2v-video` | Build WAN 2.2 Text-to-Video workflows. Dual hi-lo models, lightning LoRAs, VACE modules, and KSamplerAdvanced two-pass |
| `comfy:workflow-layout` | Lay out and organize a ComfyUI workflow cleanly on the live panel canvas. Dependency-layered node placement with no overlaps, subgraphs, colored group boxes, and subgraph rail alignment. Use when asked to tidy / clean up / organize / arrange a workflow,… |
| `comfy:z-image-txt2img` | Build Z-Image txt2img workflows. RedCraft checkpoint, Z-Image Turbo/Base LoRAs, ControlNet, and sampler presets |

## ElevenLabs (official) — `elevenlabs`

| Skill | What it does |
|---|---|
| `elevenlabs:agents` | Build voice AI agents with ElevenLabs. Use when creating voice assistants, customer service bots, interactive voice characters, or any real-time voice conversation experience, and when configuring an agent's tools, workflows, or procedures, including… |
| `elevenlabs:dubbing` | Dub audio and video into other languages using the ElevenLabs Dubbing API (dubbing_v2), preserving the original speakers' voices. Use when translating videos, podcasts, or recordings into other languages, localizing media content, reviewing or correcting… |
| `elevenlabs:music` | Generate music using ElevenLabs Music API. Use when creating instrumental tracks, songs with lyrics, background music, jingles, or any AI-generated music composition. Supports prompt-based generation, composition plans for granular control, and detailed… |
| `elevenlabs:onboarding` | Add ElevenLabs to a project from scratch. Use when the user wants to start using ElevenLabs, add text to speech, speech to text, voice agents, real-time voice for their own agent runtime (Speech Engine), sound effects, music, voice changing, voice… |
| `elevenlabs:realtime` | Use ElevenLabs Realtime models (`eleven_realtime_v1_mini`, `eleven_realtime_v1_max`), the low-latency models built for voice conversation. Use when the user wants to create an ElevenAgents agent on a Realtime model or switch an existing agent's Voice mode… |
| `elevenlabs:setup-api-key` | Fix or hand-configure an existing ElevenLabs API key. Use when a key stopped working (401 or invalid_api_key), when an administrator issued the key, when the user's role cannot create keys, or when the user already has a key and needs it in the right… |
| `elevenlabs:sound-effects` | Generate sound effects from text descriptions using ElevenLabs. Use when creating sound effects, generating audio textures, producing ambient sounds, cinematic impacts, UI sounds, or any audio that isn't speech. Supports looping, duration control, and… |
| `elevenlabs:speech-engine` | Add real-time voice conversations to a custom agent runtime with ElevenLabs Speech Engine. Use when building Speech Engine servers, WebSocket handlers, WebRTC browser clients, conversation token endpoints, interruption-aware streaming responses, or… |
| `elevenlabs:speech-to-text` | Transcribe audio to text using ElevenLabs Scribe v3. Use when converting audio/video to text, generating subtitles, transcribing meetings, or processing spoken content. |
| `elevenlabs:text-to-speech` | Convert text to speech using ElevenLabs voice AI. Use when generating audio from text, creating voiceovers, building voice apps, or synthesizing speech in 90+ languages. |
| `elevenlabs:voice-changer` | Transform the voice in an audio recording into a different target voice while preserving emotion, timing, and delivery using the ElevenLabs Voice Changer (speech-to-speech) API. Use when converting one voice to another, changing the speaker/narrator of an… |
| `elevenlabs:voice-isolator` | Remove background noise and isolate vocals/speech from audio using ElevenLabs Voice Isolator (audio isolation) API. Use when cleaning up noisy recordings, removing music or background ambience from dialogue, isolating speech from field recordings,… |

## AI Music Skills (Suno) — `bitwize-music`

| Skill | What it does |
|---|---|
| `bitwize-music:about` | Provides information about the bitwize-music plugin, its version, and its creator. Use when the user asks about the plugin, its purpose, version, or capabilities. |
| `bitwize-music:album-art-director` | Creates visual concepts for album artwork and generates AI art prompts. Use during planning for concept discussion, or after all tracks are Final for actual artwork generation. With artwork.generator set to codex or suno in config, it also has the user's… |
| `bitwize-music:album-conceptualizer` | Designs album concepts, tracklist architecture, and thematic planning through 7 structured phases. Use when planning a new album or reworking an existing album concept. |
| `bitwize-music:album-dashboard` | Shows a structured progress dashboard for an album with percentage complete per phase, blocking items, and status breakdown. Use for a quick visual overview of album progress. |
| `bitwize-music:album-ideas` | Tracks and manages album ideas including brainstorming, planning, and status updates. Use when the user wants to add, review, or organize their album idea backlog. |
| `bitwize-music:check-take` | Checks a track's Suno takes against the track file by asking Suno's listening agent - which lyric lines are not sung or are changed, tempo, voice, excluded instruments, mix problems - and by reading back the settings Suno made each take with. Free and… |
| `bitwize-music:clipboard` | Copies track content (lyrics, style prompts, streaming lyrics) to the system clipboard. Use when the user needs to paste lyrics or style prompts into Suno or other external tools. |
| `bitwize-music:cloud-uploader` | Uploads promo videos and content to Cloudflare R2 or AWS S3. Use when the user wants to host promo content for social media or distribution. |
| `bitwize-music:configure` | Sets up or edits the plugin configuration file interactively. Use on first-time setup, when config is missing, or when the user wants to change settings. |
| `bitwize-music:document-hunter` | Searches and retrieves documents from free public sources using automated browser navigation. Use when research needs primary source documents like court filings, government reports, or public records. |
| `bitwize-music:edit-take` | Fixes one thing in a Suno take without re-rolling the song - a word or a line, a cut or added line, a time range redone, an instrument added or dropped - and keeps the rest of the take's audio; also makes an instrumental version of a take. Shows the cost… |
| `bitwize-music:explicit-checker` | Scans lyrics for explicit content and verifies that explicit flags match actual content. Use before Suno generation or release to ensure accurate content ratings. |
| `bitwize-music:extend-take` | Carries a Suno take on from a point in its audio - more of a song that stopped early, or a new second half for a take that went wrong late - and joins the result into whole songs. Shows the cost and waits for a go-ahead. Use when the user says a take "ends… |
| `bitwize-music:generate` | Generates a track on Suno through Suno's official MCP server - a song, a cover of another Suno song, a track sung in a saved Voice, a spoken-word piece, or a sketch that plays a MIDI score. Runs the pre-generation gates, shows the cost, waits for a… |
| `bitwize-music:genre-creator` | Create new genre documentation files for the bitwize-music genre library. Use when the user wants to add a genre, says "/genre-creator", "neues Genre erstellen", "Genre hinzufuegen", "add genre", or asks to create genre documentation. Takes a genre name as… |
| `bitwize-music:health-check` | Runs plugin health checks (venv packages, skill registration, and album slug collisions). Use when the user asks to check plugin health, verify setup, or troubleshoot missing skills. |
| `bitwize-music:help` | Shows available skills, common workflows, and quick reference for the plugin. Use when the user asks for help, what skills are available, or how to do something. |
| `bitwize-music:import-art` | Places album art files in the correct audio and content directory locations. Use when the user has generated or downloaded album artwork that needs to be saved. |
| `bitwize-music:import-audio` | Moves audio files to the correct album location with proper path structure, or pulls an approved take's WAV and stems straight from Suno. Use when the user has downloaded WAV files from Suno or other sources that need to be organized, or wants to import… |
| `bitwize-music:import-track` | Moves track markdown files to the correct album location. Use when the user has track files in Downloads or other locations that need to be placed in an album. |
| `bitwize-music:listen` | Opens a track's Suno takes in the browser or in iTerm2 panes beside the session, or plays takes and local audio in the terminal. Use when the user wants to hear a take, compare takes, audition a generation, or says "play it" or "let me hear it". Opening… |
| `bitwize-music:lyric-refiner` | Autonomous multi-pass lyric refinement for tightening, cohesion, and album unity. Use after lyrics are written to polish a track or entire album through iterative passes. |
| `bitwize-music:lyric-reviewer` | Reviews lyrics against a quality checklist before Suno generation. Use before generating tracks to catch rhyme, prosody, pronunciation, and structural issues. |
| `bitwize-music:lyric-video` | Makes a lyric video for a track through Suno's MCP server - the album cover held under the track's approved take, with the words burned in as they are sung - and saves it beside the album's audio with the mastered audio under it. Rendering was free when… |
| `bitwize-music:lyric-writer` | Writes or reviews lyrics with professional prosody, rhyme craft, and quality checks. Use when writing new lyrics, revising existing lyrics, or when the user says 'let's work on a track. |
| `bitwize-music:mastering-engineer` | Guides audio mastering for streaming platforms including loudness optimization and tonal balance. Use when the user has approved tracks and wants to master audio files. |
| `bitwize-music:mix-engineer` | Polishes raw Suno audio by processing per-stem WAVs (vocals, backing_vocals, drums, bass, guitar, keyboard, strings, brass, woodwinds, percussion, synth, other) with targeted cleanup, EQ, and compression, then remixing into a polished stereo WAV ready for… |
| `bitwize-music:music-video` | Makes a music video for a track through Suno's Sequences - shots laid out on the song's sections, a keyframe for each, a free animatic to judge the pacing, then generated clips for the shots the user chooses - and saves the animatic and the finished video… |
| `bitwize-music:new-album` | Creates a new album with the correct directory structure and templates. Use IMMEDIATELY when the user says 'make a new album' or similar, before any discussion. |
| `bitwize-music:next-step` | Analyzes album state and recommends the optimal next action. Use when the user asks "what should I do next?" or "what's left to do? |
| `bitwize-music:plagiarism-checker` | Scans lyrics for phrases that may match existing songs using web search and LLM knowledge. Use before release to check for unintentional borrowing. |
| `bitwize-music:pre-generation-check` | Validates all pre-generation gates before sending tracks to Suno. Checks sources verified, lyrics reviewed, pronunciation resolved, explicit flag set, style prompt complete, and artist names cleared. Use before generating tracks on Suno or when the user… |
| `bitwize-music:promo-director` | Generates 15-second vertical promo videos for social media from mastered audio, and on request has Suno generate a video clip for a passage of a track (paid, in Visuals credits). Use after mastering is complete and before release, when the user wants… |
| `bitwize-music:promo-reviewer` | Reviews and iterates on social media copy in album promo/ files. Use after populating promo templates and before release to polish platform-specific posts. |
| `bitwize-music:promo-writer` | Generates platform-specific social media copy from album themes, track concepts, and lyrics. Use when promo/ templates need to be populated before release. |
| `bitwize-music:promote-idea` | Converts an album idea from IDEAS.md into an actual album project in one step. Use when the user says "promote [idea title]", "turn idea into album", or "start working on [idea]". |
| `bitwize-music:pronunciation-specialist` | Scans lyrics for pronunciation risks and prevents Suno mispronunciations. Use when writing lyrics with proper nouns, technical terms, homographs, or non-English words. |
| `bitwize-music:release-director` | Coordinates album release including QA, distribution prep, and platform uploads. Use when mastering and album art are complete and the user is ready to release. |
| `bitwize-music:release-kit` | Builds everything the DistroKid and SoundCloud upload forms ask for, so uploading an album is pasting, not typing. It makes a page with every field and a copy button, the audio and cover paths, and the checks to clear first. Nothing touches either site.… |
| `bitwize-music:rename` | Renames an album or track, updating slugs, titles, and all mirrored paths. Use when the user wants to rename an album or track. |
| `bitwize-music:researcher` | Conducts investigative-grade research with primary source analysis, cross-verification, and trial-level depth. Use when an album needs factual research, source material, or verification of claims. |
| `bitwize-music:researchers-biographical` | Researches personal backgrounds, interviews, motivations, and humanizing details. Use when research needs biographical context about people involved in the album's subject. |
| `bitwize-music:researchers-financial` | Researches SEC filings, earnings calls, analyst reports, and market data. Use when the album subject involves financial crimes, corporate stories, or market events. |
| `bitwize-music:researchers-gov` | Researches DOJ/FBI/SEC press releases, agency statements, and government sources. Use when research needs official government records or agency documentation. |
| `bitwize-music:researchers-historical` | Researches archives, contemporary accounts, and timeline reconstruction. Use when the album subject involves historical events that need primary source verification. |
| `bitwize-music:researchers-journalism` | Researches investigative articles, interviews, and news coverage. Use when research needs journalistic sources for cross-referencing or additional context. |
| `bitwize-music:researchers-legal` | Researches court documents, indictments, plea agreements, and sentencing records. Use when the album subject involves legal proceedings or criminal cases. |
| `bitwize-music:researchers-primary-source` | Researches the subject's own words from tweets, blogs, forums, and chat logs. Use when research needs direct quotes or first-person accounts. |
| `bitwize-music:researchers-security` | Researches malware analysis, CVEs, attribution reports, and hacker community sources. Use when the album subject involves cybersecurity incidents or threat actors. |
| `bitwize-music:researchers-tech` | Researches project histories, changelogs, developer interviews, and open source documentation. Use when the album subject involves technology projects or developer stories. |
| `bitwize-music:researchers-verifier` | Performs quality control, citation validation, and fact-checking before human review. Use after research is complete to verify all sources and claims before production. |
| `bitwize-music:resume` | Finds an album by name and shows detailed status with next steps. Use when the user mentions an album name or wants to continue previous work. |
| `bitwize-music:session-start` | Runs the session startup procedure - verifies setup, loads config and state, checks skill models, and reports project status. Use at the beginning of a fresh session. |
| `bitwize-music:setup` | Detects your Python environment and guides you through installing plugin dependencies. Use on first-time setup or when MCP server fails to start. |
| `bitwize-music:sheet-music-publisher` | Converts mastered audio to sheet music and creates printable songbooks. Use after mastering when the user wants sheet music or a songbook for their album. |
| `bitwize-music:sound-effects` | Makes a sound effect, a one-shot or a loop for an album through Suno's MCP server - rain for an intro, a riser, a vinyl crackle bed, a drum loop at a track's tempo. Shows the cost and waits for a go-ahead. Use when the user asks for "a sound of...", "an… |
| `bitwize-music:suno-engineer` | Constructs technical Suno style prompts for the current model family (v6, v6-wild, v6-mini), selects models and generation settings, and optimizes prompts. Use when creating or refining Suno prompts for track generation. |
| `bitwize-music:suno-voice` | Puts one of the user's saved Suno Voices on a track or a whole album so /bitwize-music:generate sings in it, takes it off again, lists the Voices on their Suno account, or gives them Suno's link to make a new one. Checks the Voice exists first; nothing is… |
| `bitwize-music:test` | Runs automated tests to validate plugin integrity across 14 categories. Use before creating PRs, after making changes to skills or templates, or to verify plugin health. |
| `bitwize-music:tutorial` | Provides interactive guided album creation for new users. Use when the user is new to the plugin or asks for a walkthrough of the album creation process. |
| `bitwize-music:validate-album` | Validates album directory structure, file locations, and content integrity. Use before release or whenever the user wants to check an album's structural health. |
| `bitwize-music:verify-sources` | Captures human source verification for tracks, timestamps it, and updates track files. Use when sources need human review before generation. |
| `bitwize-music:voice-checker` | Reviews lyrics and prose for AI-written patterns (abstract noun stacking, over-explained metaphors, cliche escalation, missing idiosyncrasy, prose AI tells). Advisory Warning/Info severity — flags issues, does not block or rewrite. Use when reviewing… |
