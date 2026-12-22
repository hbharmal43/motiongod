---
name: librosa
description: Analyse a music or voice track with librosa (tempo, beats, estimated downbeats, onsets, RMS energy curve, structural sections) and export a JSON beat map that animation keyframes, cuts and effects can be driven from. Use when motion should follow the music, when asked to "sync to the beat", "cut on the beat", "find the drop", "make it pulse with the bass", build a music/lyric video, or convert audio timing into video frames.
---

# librosa: make motion follow the music

librosa is the standard Python library for music/audio analysis. In this repo it has one job:
turn a soundtrack into **numbers on a timeline** (beats, accents, loudness, sections) that any
engine (Remotion, HyperFrames, Manim, Three.js, Blender, ffmpeg) can key off.

Current upstream release is **librosa 1.0.x** (1.0 stabilised the API and expired old
deprecations). Everything below uses keyword arguments, which 0.10+ and 1.x both require.

## Install

```bash
pip install librosa            # pulls numpy, scipy, scikit-learn, soundfile, soxr, numba
# or
conda install -c conda-forge librosa
```

- librosa 1.x decodes through **soundfile/libsndfile only**. WAV/FLAC/OGG/MP3 work with a
  modern libsndfile; `.m4a`/`.aac`/video containers usually do not. Transcode first:
  `ffmpeg -i in.m4a -ac 1 -ar 22050 song.wav` (or use `beatmap.py --ffmpeg`).
- First import is slow (numba JIT). That is normal.

## Fast path: `scripts/beatmap.py`

```bash
python scripts/beatmap.py song.mp3 -o beatmap.json --fps 30
python scripts/beatmap.py song.wav --fps 60 --sections 6 --energy-rate 60
python scripts/beatmap.py voiceover.wav --no-sections        # speech: onsets + energy only
```

Output (times in seconds; `*_frames` lists only when `--fps` is given):

```json
{
  "duration": 183.42, "tempo": 122.5,
  "beats": [0.52, 1.01, 1.50],
  "downbeats_estimate": [0.52, 2.48], "downbeat_phase": 0, "beats_per_bar": 4,
  "onsets": [0.12, 0.52, 0.77],
  "energy_rate": 30, "energy": [{"t": 0.0, "rms": 0.03}, {"t": 0.033, "rms": 0.05}],
  "sections": [{"start": 0.0, "end": 31.2, "label": 0}, {"start": 31.2, "end": 62.9, "label": 1}],
  "fps": 30, "duration_frames": 5503,
  "beats_frames": [16, 30, 45], "downbeats_frames": [16, 74],
  "onsets_frames": [4, 16, 23], "sections_frames": [[0, 936], [936, 1887]]
}
```

| Field | Use it for |
|---|---|
| `beats` | Cuts, scale pops, camera bumps, text reveals on every beat |
| `downbeats_estimate` | Bigger moves: scene changes, colour swaps, every bar (4 beats) |
| `onsets` | Fine hits: particles, glitches, per-note sparkle (denser than beats) |
| `energy` (0..1) | Continuous drivers: bloom intensity, shake amplitude, background brightness |
| `sections` | Act structure: intro / verse / chorus / drop. Same `label` = musically similar part |

## Minimal librosa code (if you need something custom)

```python
import numpy as np, librosa

y, sr = librosa.load("song.wav", sr=22050, mono=True)
hop = 512
duration = librosa.get_duration(y=y, sr=sr)

oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
tempo, beat_frames = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=hop)
tempo = float(np.atleast_1d(tempo)[0])          # may be scalar or 1-element array
beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)

onset_times = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, units="time")

rms = librosa.feature.rms(y=y, hop_length=hop)[0]
rms_times = librosa.times_like(rms, sr=sr, hop_length=hop)
```

Sections (what `beatmap.py` does): beat-synchronous chroma + MFCC via
`librosa.util.sync(features, beat_frames)`, then `librosa.segment.agglomerative(data, k)`,
which returns the column index where each of `k` segments starts. Column `j` of beat-synced
data starts at beat `j-1` (column 0 starts at t=0).

## Seconds to frames

Every engine works in frames. Convert once, consistently:

```python
frame = round(t_seconds * fps)        # nearest frame; use this for events
t_seconds = frame / fps
```

- Use the **same fps** as the render (Remotion `fps`, HyperFrames composition fps, ffmpeg `-r`).
- Round, don't floor: flooring makes every hit land up to one frame early-ish and late hits drift.
- Beat interval in frames = `fps * 60 / tempo` (122.5 BPM @ 30 fps = 14.7 frames). It is not an
  integer, so **never** place beats with `i * interval`; read the actual `beats_frames` list.
- Visual hits read better 1-2 frames **early** (light arrives before sound is perceived as late).
  Apply a global offset like `frame - 1` if hits feel late on review.

## Snapping cuts to beats

Given a rough edit plan (desired cut times), snap each cut to the nearest beat, preferring
downbeats for big scene changes:

```python
import bisect, json
bm = json.load(open("beatmap.json"))

def snap(t, grid, max_shift=0.25):
    i = bisect.bisect_left(grid, t)
    cands = [g for g in grid[max(0, i-1):i+1]]
    best = min(cands, key=lambda g: abs(g - t)) if cands else t
    return best if abs(best - t) <= max_shift else t

cuts = [snap(t, bm["downbeats_estimate"], 0.6) for t in [4.0, 9.5, 15.2]]
hits = [snap(t, bm["beats"]) for t in [1.1, 2.3]]
```

Patterns that work:

- **Shot length in bars**, not seconds: shots of 2 or 4 bars feel edited; arbitrary lengths feel random.
- **Section starts are the drops.** Put the biggest visual change at `sections[i].start`.
- **Energy as an envelope:** smooth before use (`np.convolve` with a 5-10 sample window) or
  attack/release it (fast up, slow down) so motion doesn't jitter.
- **Beat pulse:** `scale = 1 + 0.08 * exp(-(frame - last_beat_frame) / 4)`; decays between beats.
- **Onset density** per second tells you where the track is busy: calm the visuals there.

Consuming the JSON in Remotion (sketch; see the `remotion` plugin for the real APIs):

```tsx
const frame = useCurrentFrame();
const last = beatmap.beats_frames.filter(f => f <= frame).at(-1) ?? -999;
const pulse = 1 + 0.08 * Math.exp(-(frame - last) / 4);
const e = beatmap.energy[Math.min(beatmap.energy.length - 1, Math.round(frame / fps * beatmap.energy_rate))].rms;
```

## Pitfalls

- **Downbeats are estimated.** librosa has no downbeat tracker. `beatmap.py` picks the beat
  phase with the most low-end + onset energy. It is often right for 4/4 pop/EDM and can be off
  by 1-3 beats otherwise. Check by ear/eye; if wrong, shift: `beats[phase::4]` for another
  `phase`, or set `--beats-per-bar 3` for waltz time.
- **Tempo octave errors** (reports 60 instead of 120, or 170 instead of 85). Pass
  `--start-bpm` near the true tempo, or halve/double the beat list yourself.
- **Intro/outro without drums** gets few or no beats (`trim=True` by default). Don't assume
  beats cover `[0, duration]`.
- **Live/rubato music** has drifting tempo: always use the beat list, never a fixed grid.
- **Speech**: beat tracking is meaningless; use `onsets` + `energy` or, better, `whisperx` word times.
- **Sample rate** only changes precision slightly; keep 22050 for speed. Times are absolute seconds,
  so they are valid for the original file at any sample rate.
- **Trimmed/offset audio**: if the soundtrack starts at frame N in the video, add N to every frame
  value (or analyse the exact file you will mux).
- `librosa.load` resamples to 22050 Hz by default; `sr=None` keeps native rate.

## Hands off to

- `video-studio:openverse` — find a CC-licensed track to analyse (keep `CREDITS.txt`).
- `video-studio:whisperx` — word timings for lyrics/VO; combine with `beats` for kinetic type.
- `remotion` / `hyperframes` plugins — consume `beatmap.json` frame lists in compositions.
- `video-studio:manim` — `self.wait()` durations from beat deltas for maths explainers on music.
- `video-studio:three-quarks` — emit particle bursts on `onsets`; scale rate by `energy`.
- `video-studio:react-postprocessing` — drive bloom/chromatic aberration intensity from `energy`.
- `video-studio:tweakpane` — expose offset/threshold sliders while tuning the sync.
- `video-studio:effectcraft` — composite passes timed to `sections`.
- `video-studio:ffmpeg` — transcode inputs to WAV, then mux the final audio with `-shortest`.
- `video-studio:video-studio` — the overall pipeline router.

Docs: https://librosa.org/doc/latest/ (beat: `librosa.beat.beat_track`, onsets:
`librosa.onset.onset_detect`, segmentation: `librosa.segment.agglomerative`).

Source & license: [librosa/librosa](https://github.com/librosa/librosa), ISC License. `scripts/beatmap.py` is original to this repo.
