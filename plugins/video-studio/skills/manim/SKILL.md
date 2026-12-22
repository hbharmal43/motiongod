---
name: manim
description: Programmatic math and explainer animation with Manim Community Edition (Python) - equations, graphs, geometry, algorithm walkthroughs, 2D/3D scenes rendered to MP4/MOV/WebM/GIF or PNG sequences, with voiceover timing. Use when the user asks for a math/science/education explainer, "3Blue1Brown style" animation, animated formulas or LaTeX, function plots, proof or algorithm visualisations, or any scene described as `manim`.
---

# manim: formulas and explainers as code

Manim Community Edition (`manim`, imported as `from manim import *`). Current release at time of writing: **v0.22.1**. This is **not** ManimGL (`3b1b/manim`, `manimgl`): the APIs differ and install instructions are not interchangeable. If you see `from manimlib import *`, that is ManimGL code and must be ported.

Docs: https://docs.manim.community/en/stable/

## Install

Recommended path (uv):

```bash
uv init manimations && cd manimations
uv add manim                 # Linux first: sudo apt install build-essential python3-dev libcairo2-dev libpango1.0-dev
                             # macOS first: brew install cairo pkg-config
uv run manim checkhealth     # verify
```

Plain pip in an existing venv also works: `pip install manim`.

Optional extras:
- **LaTeX** (only for `Tex` / `MathTex`): MiKTeX (Windows), MacTeX (macOS), `texlive-full` or a smaller TeX Live with the packages listed in the docs (Linux). `Text`, `MarkupText`, shapes and plots need no LaTeX.
- **Typst** (alternative to LaTeX, no system install): `uv add "manim[typst]"`, then `Typst(...)` / `MathTypst(...)`.
- **Voiceover plugin**: `pip install --upgrade "manim-voiceover[gtts]"` (other extras: `azure`, `openai`, `elevenlabs`, `all`...).

## Minimal working example

```python
# scene.py
from manim import *

class Hello(Scene):
    def construct(self):
        title = Text("Pythagoras", font_size=72)
        eq = MathTex(r"a^2 + b^2 = c^2").next_to(title, DOWN)
        self.play(Write(title))
        self.play(FadeIn(eq, shift=UP))
        self.wait(1)
        self.play(eq.animate.scale(1.5).set_color(YELLOW), run_time=1.5)
        self.wait()
```

```bash
uv run manim -pql scene.py Hello     # fast 480p15 preview, opens the file
uv run manim -qh scene.py Hello      # 1080p60 final
```

Output lands in `media/videos/scene/1080p60/Hello.mp4` (pattern: `{media_dir}/videos/{module_name}/{pixel_height}p{fps}/`).

## Core model

- A `Scene` subclass with `construct()`. Everything happens on one timeline: `self.play(...)` advances time by the animation's `run_time` (default 1 s), `self.wait(t)` holds (default 1 s), `self.add(...)` / `self.remove(...)` change the frame instantly.
- Coordinates are scene units, not pixels. Default frame is **8 units tall** and ~14.22 wide (16:9). Origin is the centre. Direction constants: `UP DOWN LEFT RIGHT UL UR DL DR ORIGIN`.
- Every frame is a pure function of the timeline, so renders are deterministic (good for sync with audio).

## The patterns that matter

1. **Creation animations**: `Create(shape)`, `Write(text_or_tex)`, `DrawBorderThenFill`, `FadeIn(m, shift=UP)`, `GrowFromCenter`, `SpinInFromNothing`. Removal: `FadeOut`, `Uncreate`, `Unwrite`.
2. **`.animate` syntax**: `self.play(sq.animate.shift(RIGHT*2).rotate(PI/4).set_fill(BLUE, 0.6))`. Chained calls become one interpolated animation. Pass animation kwargs to `play`: `self.play(m.animate.move_to(ORIGIN), run_time=2, rate_func=smooth)`.
3. **Transforms**: `Transform(a, b)` (a becomes b, keep referencing `a`), `ReplacementTransform(a, b)` (then use `b`), `TransformMatchingTex(eq1, eq2)` / `TransformMatchingShapes` for equation-step morphs, `FadeTransform` for unrelated shapes.
4. **Text vs Tex**: `Text("plain", font="Inter", font_size=48)` uses Pango (any installed font, no LaTeX). `MarkupText("<b>bold</b> <span fgcolor='#ff0'>x</span>")` for inline styling. `MathTex(r"\int_0^1 x\,dx")` is math mode; `Tex(r"Text and $x^2$")` is text mode. Always use raw strings `r"..."`.
5. **Colour parts of an equation**: split with substrings, then index: `eq = MathTex("a^2", "+", "b^2", "=", "c^2"); eq[0].set_color(RED)`, or `MathTex(r"a^2+b^2=c^2", substrings_to_isolate=["a","b","c"]).set_color_by_tex("a", RED)`.
6. **Layout**: `VGroup(a, b, c).arrange(DOWN, buff=0.4, aligned_edge=LEFT)`, `.next_to(other, RIGHT, buff=0.2)`, `.to_edge(UP)`, `.to_corner(UL)`, `.move_to(point_or_mobject)`, `.align_to(m, LEFT)`, `.scale_to_fit_width(config.frame_width - 1)`.
7. **Staggering**: `LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.1)`, `AnimationGroup(a, b, lag_ratio=0)`, `Succession(a, b)`. `LaggedStartMap(FadeIn, group, shift=UP)`.
8. **Rate functions** (easing): `rate_func=linear | smooth (default) | rush_into | rush_from | there_and_back | there_and_back_with_pause | double_smooth | wiggle | lingering`, plus `rate_functions.ease_in_out_cubic`, `ease_out_back`, `ease_in_expo`, etc.
9. **Value-driven animation**: a `ValueTracker` plus updaters.
   ```python
   t = ValueTracker(0)
   dot = always_redraw(lambda: Dot(axes.c2p(t.get_value(), np.sin(t.get_value())), color=YELLOW))
   label = always_redraw(lambda: DecimalNumber(t.get_value(), num_decimal_places=2).next_to(dot, UP))
   self.add(dot, label)
   self.play(t.animate.set_value(2 * PI), run_time=4, rate_func=linear)
   ```
   Lighter alternative: `m.add_updater(lambda mob, dt: mob.rotate(dt))`; remove with `m.clear_updaters()`.
10. **Plots**: `axes = Axes(x_range=[-3, 3, 1], y_range=[-1, 9, 2], tips=False).add_coordinates()`; `graph = axes.plot(lambda x: x**2, color=BLUE)`; `axes.get_graph_label(graph, "x^2")`; `axes.get_area(graph, x_range=[0, 2], opacity=0.4)`; `axes.get_riemann_rectangles(graph, dx=0.25)`. `NumberPlane()` for a grid background, `NumberLine` for 1D.
11. **Indication / emphasis**: `Indicate(m)`, `Circumscribe(m)`, `Flash(point)`, `Wiggle(m)`, `FocusOn(point)`, `ShowPassingFlash(path.copy().set_color(YELLOW))`. `SurroundingRectangle(m, buff=0.1)` and `Brace(m, DOWN).get_text("n")` for annotations.
12. **Camera moves (2D)**: subclass `MovingCameraScene`; animate `self.camera.frame`:
    ```python
    class Zoom(MovingCameraScene):
        def construct(self):
            self.play(self.camera.frame.animate.scale(0.5).move_to(target))
            self.play(Restore(self.camera.frame))  # after self.camera.frame.save_state()
    ```
13. **3D**: subclass `ThreeDScene`; `self.set_camera_orientation(phi=70*DEGREES, theta=-45*DEGREES)`; `ThreeDAxes()`, `Surface(lambda u, v: axes.c2p(u, v, f(u, v)), u_range=[-2, 2], v_range=[-2, 2], resolution=(24, 24))`, `Sphere`, `Cube`; `self.begin_ambient_camera_rotation(rate=0.2)` / `self.stop_ambient_camera_rotation()`; `self.move_camera(phi=..., theta=..., run_time=2)`; keep 2D labels flat with `self.add_fixed_in_frame_mobjects(title)`.
14. **Code and images**: `Code(code_string="...", language="python")` (check the signature for your version; it changed in 0.19), `ImageMobject("logo.png").scale(0.5)`, `SVGMobject("icon.svg")`.
15. **Sections** for chaptered output: `self.next_section("Intro")` and render with `--save_sections` to get one file per section in `.../sections/`.
16. **Reusable look**: set globals at the top of the file, before any scene: `config.background_color = "#0f1117"`, `Text.set_default(font="Inter")`, `MathTex.set_default(color=WHITE)`.

## Syncing to voiceover / audio

Manim time is explicit, so sync is just arithmetic. Three approaches, simplest first:

**A. Timings you already have** (e.g. from `whisperx` word timestamps or a `librosa` beatmap). Drive `run_time` and `wait` from the cue list and add the audio once:

```python
cues = [(0.0, "intro"), (2.4, "equation"), (5.1, "graph")]   # seconds, from whisperx/librosa
class Synced(Scene):
    def construct(self):
        self.add_sound("vo.wav")                      # starts at the current scene time
        def until(t): 
            gap = t - self.time
            if gap > 0: self.wait(gap)
        until(cues[1][0]); self.play(Write(eq), run_time=1.2)
        until(cues[2][0]); self.play(Create(graph), run_time=2)
```

`self.time` is the current scene time in seconds. `add_sound(file, time_offset=0, gain=None)` mixes into the scene's audio track.

**B. manim-voiceover** generates TTS (or records you) and gives the duration back:

```python
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService

class Explainer(VoiceoverScene):
    def construct(self):
        self.set_speech_service(GTTSService(lang="en"))
        with self.voiceover(text="This circle is drawn as I speak.") as tracker:
            self.play(Create(Circle()), run_time=tracker.duration)
```

Bookmarks trigger mid-sentence: put `<bookmark mark='A'/>` in the text, then `self.wait_until_bookmark("A")` and `run_time=tracker.time_until_bookmark("B")` (word timing needs a service/transcriber that supports it; see the plugin docs).

**C. Subtitles**: `self.play(anim, subcaption="Text", subcaption_duration=2)` or `self.add_subcaption("Text", duration=2)` writes an `.srt` next to the video. Burn it in later with `ffmpeg`.

## Render and export settings

| Flag | Meaning |
|---|---|
| `-q l / m / h / p / k` (written `-ql`, `-qh`, ...) | 854x480@15, 1280x720@30, 1920x1080@60 (default), 2560x1440@60, 3840x2160@60 |
| `-p` | open the result when done |
| `-r W,H` | custom pixel resolution (see aspect-ratio pitfall) |
| `--fps N` (`--frame_rate`) | override frame rate |
| `--format auto\|mp4\|mov\|webm\|gif\|png\|png-sequence\|none` | `auto` = MP4, or MOV when transparent; `png` saves only the last frame |
| `-s` | save last frame as PNG (thumbnails, still checks) |
| `-t` (`--transparent`) | alpha. MOV uses QuickTime Animation (`qtrle`, argb); `--format webm -t` gives VP9 `yuva420p` |
| `-a` | render every scene in the file |
| `-n 3,6` | render only animations 3 to 6 (fast iteration) |
| `-o NAME` | output file name; `--media_dir DIR` changes the root |
| `--save_sections` | one file per `next_section` |
| `--disable_caching` | force re-render of every partial movie |
| `-c manim.cfg` | config file; a `manim.cfg` in the working dir is picked up automatically |
| `--renderer cairo\|opengl` | cairo is the default and the safe choice for files |
| `--max-inflight-encoders 4` | overlap encoding with rendering (new in 0.22) |
| `--video-codec`, `--pixel-format`, `--encoder-option KEY=VALUE` | control the segment encoder (new in 0.22) |

Note: `-l` is now `--live-preview`, not "low quality". Use `-ql`.

**In-file config** (put above the scene class, or in `manim.cfg` under `[CLI]`):

```python
config.pixel_width, config.pixel_height = 1080, 1920   # 9:16 vertical
config.frame_height = 16                                # keep units square:
config.frame_width = 9                                  # frame_width/frame_height must equal pixel aspect
config.frame_rate = 30
config.background_color = "#101014"
```

For delivery, render a master (`-qh` or `-qk`, or a `png-sequence`) and hand it to `ffmpeg` for platform encodes, loudness, captions and resizing.

## Common pitfalls

- **Wrong Manim**: ManimGL snippets (`manimlib`, `ShowCreation`, `self.embed()`, `TexText`) do not run in CE. Use `Create`, `Tex`.
- **LaTeX missing**: `MathTex` raises a LaTeX error / `FileNotFoundError: latex`. Install LaTeX, switch to `MathTypst`, or use `Text` for non-math.
- **Aspect ratio**: changing `pixel_width/height` (or `-r`) does not recompute `frame_width`. Set `config.frame_width`/`frame_height` to the same ratio or the image is stretched and content falls off-frame.
- **Transform identity**: after `Transform(a, b)`, `a` is on screen (looking like `b`); `b` is not. Use `ReplacementTransform` when you want to keep working with `b`.
- **Updaters inside `.animate`**: `.animate` interpolates start and end states only; use `ValueTracker` + `always_redraw` for things that must follow a path or depend on other objects.
- **`always_redraw` rebuilds every frame**: keep the lambda cheap (no `MathTex` with new strings every frame if you can avoid it; prefer `DecimalNumber` and updaters).
- **Mobject added twice / missing**: `play(FadeIn(m))` adds `m`; `play(m.animate...)` requires `m` already on screen or it pops in. Group membership matters: animating a `VGroup` moves its children.
- **Fonts**: `Text(font="X")` silently falls back if the font is not installed; list with `manimpango.list_fonts()`.
- **Stale caching**: if an edit does not show up, run with `--disable_caching` or delete `media/videos/<file>/<quality>/partial_movie_files`.
- **Long renders**: iterate with `-ql` and `-n`, render final once. Heavy 3D `Surface` resolution and many `always_redraw` objects dominate time.
- **Audio drift**: put `add_sound` at the scene start and derive every wait from `self.time`, not accumulated guesses.

## Hands off to

- `ffmpeg` - encode the master to H.264/ProRes/WebM, mux voiceover and music, loudnorm to -14 LUFS, burn the `.srt`, resize to 9:16 / 1:1 / 16:9, concat scenes, GIF.
- `whisperx` - word-level timestamps from a recorded voiceover to drive `run_time`/`wait` cues and captions.
- `librosa` - beat/onset times so animations land on the music.
- `openverse` - CC-licensed music and SFX beds.
- `effectcraft` - composite Manim renders (use `-t` for alpha) with titles, glow, grain and other effects.
- `react-postprocessing`, `three-quarks` - when the piece needs a WebGL 3D/particle look rather than diagrammatic math.
- `tweakpane` - only for browser-based engines; Manim tuning is done in code.
- `video-studio` - the router that decides whether Manim is the right engine and chains the stages.

Source & license: Manim Community Edition, https://github.com/ManimCommunity/manim (MIT). manim-voiceover, https://github.com/ManimCommunity/manim-voiceover (MIT). This skill is an independent usage guide.
