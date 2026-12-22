---
name: whisperx
description: Transcribe speech locally with WhisperX (faster-whisper + wav2vec2 forced alignment) to get word-level timestamps, optional speaker labels, and convert them into SRT, ASS karaoke (\k timing) or a words JSON for animated captions. Use when a video needs captions/subtitles, karaoke or kinetic typography synced to a voiceover, lyric timing, "word-by-word" or "TikTok-style" captions, or speaker-labelled transcripts.
---

# whisperx: word-perfect caption timing

WhisperX runs Whisper (via faster-whisper, batched) and then **force-aligns** the text to the
audio with a wav2vec2 phoneme model, so every word gets its own `start`/`end`. Optional
pyannote diarization adds `speaker` labels. Everything runs locally and is free.

Pipeline in this repo: **VO / song → whisperx JSON → `scripts/words_to_captions.py` → SRT / ASS / words JSON → engine.**

## Install

```bash
pip install whisperx            # or run without installing: uvx whisperx
pip install "whisperx[fast]"    # optional: Numba-accelerated alignment (30-100x faster on long audio)
```

- **ffmpeg must be on PATH** (audio decoding). See `video-studio:ffmpeg`.
- **GPU (NVIDIA):** upstream says install the **CUDA toolkit 12.8** before WhisperX (Linux and
  Windows). Check with `python -c "import torch; print(torch.cuda.is_available())"`. If it
  prints `False`, you are on CPU: either fix the torch/CUDA install or use the CPU settings below.
- **CPU / macOS:** use `--device cpu --compute_type int8`. `float16` is GPU-only; the
  CLI default `--compute_type default` means float16 on GPU, float32 on CPU. int8 is much faster
  on CPU with a small accuracy cost.
- **Diarization (speaker labels):** needs a Hugging Face **read** token
  (https://huggingface.co/settings/tokens) **and** accepting the user agreement for
  `pyannote/speaker-diarization-community-1` on Hugging Face while logged in. Pass the token with
  `--hf_token` (CLI) or `DiarizationPipeline(token=...)` (Python). Never commit the token.
- Models download on first run (to `~/.cache` by default; override with `--model_dir`).

## CLI

```bash
# Default model is "small". JSON keeps word timings; -f all also writes srt/vtt/txt/tsv.
whisperx voiceover.wav -f json -o out/

# CPU (Windows/macOS/no NVIDIA)
whisperx voiceover.wav --device cpu --compute_type int8 --model small -f json -o out/

# Best timing on GPU; language fixed (skips detection, picks the right align model)
whisperx voiceover.wav --model large-v2 --language en --batch_size 8 -f json -o out/

# Speaker labels
whisperx interview.wav --model large-v2 --diarize --min_speakers 2 --max_speakers 2 \
  --hf_token "$HF_TOKEN" -f json -o out/

# Quick look: underline each word as it is spoken in the .srt/.vtt
whisperx voiceover.wav --highlight_words True -f srt -o out/
```

Useful flags (all from `whisperx --help` upstream):

| Flag | Why |
|---|---|
| `--model` | `tiny`/`base`/`small`(default)/`medium`/`large-v2`/`large-v3`... bigger = better text |
| `--language en` | Skip detection; required for consistent alignment model choice |
| `--batch_size N` | Default 8. Lower if GPU OOM |
| `--compute_type` | `default`, `float16`, `float32`, `int8` |
| `--output_format/-f` | `all`, `srt`, `vtt`, `txt`, `tsv`, `json`, `aud` |
| `--align_model` | Override the wav2vec2 model (needed for languages without a default) |
| `--max_line_width`, `--max_line_count`, `--segment_resolution sentence\|chunk` | Built-in subtitle line shaping |
| `--hotwords "Remotion, HyperFrames"` / `--initial_prompt` | Help with brand names and jargon |
| `--suppress_numerals` | Spell numbers as words so they **can** be aligned (see pitfalls) |
| `--vad_method silero\|pyannote`, `--vad_onset`, `--chunk_size` | If quiet speech is skipped, lower `--vad_onset` |
| `--interleaved_context` | Context-aware batching on long audio (better punctuation/proper nouns) |
| `--no_align` | Disables word timings. Don't use it for captions |

## Python

```python
import whisperx, json

device = "cuda"            # "cpu" on CPU/macOS
compute_type = "float16"   # "int8" on CPU or low VRAM
audio = whisperx.load_audio("voiceover.wav")

model = whisperx.load_model("large-v2", device, compute_type=compute_type)
result = model.transcribe(audio, batch_size=16)           # segment-level, not word-level yet

model_a, metadata = whisperx.load_align_model(language_code=result["language"], device=device)
result = whisperx.align(result["segments"], model_a, metadata, audio, device,
                        return_char_alignments=False)     # now has word timings

# optional speakers
# from whisperx.diarize import DiarizationPipeline
# diarize = DiarizationPipeline(token=HF_TOKEN, device=device)
# result = whisperx.assign_word_speakers(diarize(audio, min_speakers=2, max_speakers=2), result)

json.dump(result, open("voiceover.json", "w", encoding="utf-8"), ensure_ascii=False)
```

Free memory between stages on small GPUs: `import gc, torch; del model; gc.collect(); torch.cuda.empty_cache()`.

## Output shape (aligned JSON)

```json
{
  "segments": [
    {"start": 0.50, "end": 2.20, "text": "Hello there, welcome to the show.",
     "words": [{"word": "Hello", "start": 0.50, "end": 0.80, "score": 0.93, "speaker": "SPEAKER_00"},
               {"word": "2014.", "score": null}]}
  ],
  "word_segments": [{"word": "Hello", "start": 0.50, "end": 0.80, "score": 0.93}],
  "language": "en"
}
```

Words that contain no characters from the alignment model's dictionary (digits, currency,
symbols such as `2014.` or `£13.60`) come back **without `start`/`end`**. Always handle that.

## `scripts/words_to_captions.py`

Standard library only. Groups words into caption **pages** and writes any of four formats:

```bash
python scripts/words_to_captions.py out/voiceover.json \
  --srt captions.srt --ass karaoke.ass --words words.json --pages pages.json \
  --max-chars 32 --max-gap 0.6 --max-duration 4 --linger 0.2

# Short punchy social captions, 2 lines, smooth sweep fill, vertical video
python scripts/words_to_captions.py vo.json --ass vo.ass --max-chars 18 --line-chars 10 \
  --kf --upper --font "Montserrat" --size 88 --width 1080 --height 1920 --margin-v 380
```

- **Page breaks** when the next word would exceed `--max-chars`, the silence gap exceeds
  `--max-gap`, the page would run longer than `--max-duration`, `--max-words` is hit, the previous
  word ends a sentence (disable with `--no-punct-break`), or the speaker changes.
- **Unaligned words** get interpolated times (and inherit the neighbouring speaker), so nothing is dropped.
- `--linger` holds each page a little after its last word without overlapping the next page.
- `--words words.json` → flat `[{"word","start","end"[,"speaker"]}]` in seconds: drop into a
  Remotion/HyperFrames composition or a web animation and convert with `Math.round(t * fps)`.
- `--pages pages.json` → `[{"start","end","text","words":[...]}]`: one entry per on-screen caption,
  the shape most kinetic-caption components want (render the page, highlight the active word).
- **ASS karaoke**: one `Dialogue` per page; each word is `{\kNN}word` where NN is centiseconds.
  Silent gaps are emitted as empty `{\kNN}` so the highlight stays in sync. Text starts in
  `--color` (ASS SecondaryColour) and switches to `--highlight` (PrimaryColour) as each word is
  spoken. `\k` switches instantly; `--kf` sweeps left-to-right across the word.

Burn ASS or SRT into video with ffmpeg (libass build):

```bash
ffmpeg -i video.mp4 -vf "ass=karaoke.ass" -c:a copy captioned.mp4
ffmpeg -i video.mp4 -vf "subtitles=captions.srt:force_style='Fontsize=28'" -c:a copy captioned.mp4
```

Keep `--width/--height` equal to the video resolution, or ASS sizes/margins will be scaled.

## Patterns for motion video

- **Caption from the final mix's VO stem**, not the music bed. Music makes alignment worse.
- **Lyrics:** separate vocals first if possible; Whisper often hallucinates on dense music.
  If you already have correct lyrics, keep whisperx timings but replace the text.
- **Active word:** `active = words.find(w => t >= w.start && t < w.end)`; scale/colour it.
  Add a 1-2 frame lead so the highlight never trails the voice.
- **Beat + word:** combine with `video-studio:librosa` beats; e.g. emphasis words land on a beat pulse.
- **Brand names:** pass `--hotwords` or `--initial_prompt`; check spelling of every proper noun.
- Proofread the text; timing from alignment is trustworthy, words still need a human/agent pass.

## Pitfalls

- `float16` on CPU fails: use `--compute_type int8` (or `float32`).
- Numbers/symbols lose timings: use `--suppress_numerals` when exact timing of figures matters,
  or rely on the script's interpolation.
- Languages without a default align model need `--align_model <HF wav2vec2 model>`. Defaults
  exist for en/fr/de/es/it via torchaudio and many others via Hugging Face (`DEFAULT_ALIGN_MODELS_HF`
  in upstream `alignment.py`).
- `--no_align` output has no word timings; the subtitle shaping flags also need alignment.
- Diarization 401/403 = token missing or model agreement not accepted. Overlapping speech and
  speaker labels are imperfect; review them.
- Long files: lower `--chunk_size` if segments are too long; VAD may skip whispers (lower `--vad_onset`).
- Upstream notes `.ass` output was removed from the CLI in v3; that's what the script here is for.

## Hands off to

- `remotion` plugin (captions rules) and `hyperframes` plugin (installed separately): feed `words.json` / `pages.json`.
- `video-studio:ffmpeg` — extract audio (`ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 vo.wav`) and burn in ASS/SRT.
- `video-studio:librosa` — beats/energy to sync caption pops with music.
- `video-studio:manim` — time `Write()`/`FadeIn()` of on-screen text to word starts.
- `video-studio:react-postprocessing`, `video-studio:three-quarks` — glow/particles on emphasised words.
- `video-studio:tweakpane` — tune lead offset, max chars and colours live.
- `video-studio:openverse` — music bed under the VO (attribute it).
- `video-studio:effectcraft` — composite caption layers over the render.
- `video-studio:video-studio` — overall pipeline router.

Source & license: [m-bain/whisperX](https://github.com/m-bain/whisperX), BSD-2-Clause. Diarization model `pyannote/speaker-diarization-community-1` is CC-BY-4.0 (gated on Hugging Face). `scripts/words_to_captions.py` is original to this repo.
