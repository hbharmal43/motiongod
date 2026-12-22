#!/usr/bin/env python3
"""beatmap.py - analyse a music track into a JSON "beat map" for driving animation.

Output JSON (all times in seconds, floats rounded to ms):
{
  "source": "song.mp3", "sr": 22050, "hop_length": 512,
  "duration": 183.42,
  "tempo": 122.5,                     # global BPM estimate
  "beats": [0.52, 1.01, ...],         # beat times
  "downbeats_estimate": [0.52, 2.48, ...],  # every Nth beat, phase picked heuristically (NOT a real downbeat tracker)
  "beats_per_bar": 4,
  "onsets": [0.12, 0.52, ...],        # transient / note-attack times
  "energy": [{"t": 0.0, "rms": 0.03}, ...],  # RMS loudness normalised 0..1, sampled at --energy-rate Hz
  "sections": [{"start": 0.0, "end": 31.2, "label": 0}, ...],  # structural segments (agglomerative clustering)
  "fps": 30,                          # only when --fps is given, together with *_frames lists
  "beats_frames": [16, 30, ...], "downbeats_frames": [...], "onsets_frames": [...], "sections_frames": [[0, 936], ...]
}

Usage:
  python beatmap.py song.mp3 -o beatmap.json
  python beatmap.py song.wav -o beatmap.json --fps 30 --sections 6 --energy-rate 30

Requires: pip install librosa   (librosa >= 0.10; tested against the 1.x API)
librosa 1.x decodes through soundfile/libsndfile only. If a format fails to load
(e.g. .m4a/.aac), pass --ffmpeg to transcode to a temp WAV first, or convert it yourself.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

try:
    import librosa
except ImportError:  # pragma: no cover
    sys.exit("librosa is not installed: pip install librosa")


def r3(x) -> float:
    return round(float(x), 3)


def load_audio(path: str, sr: int, use_ffmpeg: bool):
    if not use_ffmpeg:
        try:
            return librosa.load(path, sr=sr, mono=True)
        except MemoryError:
            raise
        except Exception as exc:  # soundfile could not decode
            if not shutil.which("ffmpeg"):
                raise SystemExit(f"Could not decode {path!r} ({exc}). Install ffmpeg or convert to WAV first.")
            print(f"[beatmap] soundfile failed ({exc}); retrying via ffmpeg", file=sys.stderr)
    if not shutil.which("ffmpeg"):
        raise SystemExit("--ffmpeg given but ffmpeg is not on PATH")
    tmpdir = tempfile.mkdtemp(prefix="beatmap_")
    wav = os.path.join(tmpdir, "audio.wav")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), wav],
            check=True,
        )
        return librosa.load(wav, sr=sr, mono=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def estimate_downbeats(beat_frames: np.ndarray, onset_env: np.ndarray, y_low_env: np.ndarray, per_bar: int):
    """Pick the beat phase (0..per_bar-1) whose beats carry the most low-end + onset energy.

    librosa has no downbeat tracker; this heuristic works for most 4/4 pop/EDM but can be
    off by one or more beats. Treat it as a starting point and let a human/agent nudge
    the phase if accents look wrong.
    """
    if len(beat_frames) < per_bar * 2:
        return beat_frames[:1], 0
    n = min(len(onset_env), len(y_low_env))
    bf = beat_frames[beat_frames < n]
    o = onset_env[:n] / (onset_env[:n].max() or 1.0)
    lo = y_low_env[:n] / (y_low_env[:n].max() or 1.0)
    score = o[bf] + lo[bf]
    phases = [score[p::per_bar].mean() for p in range(per_bar)]
    phase = int(np.argmax(phases))
    return beat_frames[phase::per_bar], phase


def compute_sections(y, sr, hop, beat_frames, duration, k):
    """Structural segmentation: beat-synchronous chroma+MFCC -> agglomerative clustering."""
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13)
    n = min(chroma.shape[1], mfcc.shape[1])
    feats = np.vstack([
        librosa.util.normalize(chroma[:, :n], axis=0),
        librosa.util.normalize(mfcc[:, :n], axis=1),
    ])
    if len(beat_frames) >= 8:
        idx = np.unique(np.clip(beat_frames, 0, n - 1))
        idx = idx[idx > 0]
        data = librosa.util.sync(feats, idx, aggregate=np.median)  # columns: [0,b0), [b0,b1), ... , [bN, end)
        col_start_frames = np.concatenate([[0], idx])[: data.shape[1]]
    else:  # no usable beat grid: fall back to ~0.5 s blocks
        step = max(1, int(round(0.5 * sr / hop)))
        idx = np.arange(step, n, step)
        data = librosa.util.sync(feats, idx, aggregate=np.mean)
        col_start_frames = np.concatenate([[0], idx])[: data.shape[1]]

    if k is None:
        k = int(np.clip(round(duration / 30.0), 2, 10))
    k = int(max(1, min(k, data.shape[1])))
    bounds = librosa.segment.agglomerative(data, k)  # column indices of segment starts (first is 0)
    starts = librosa.frames_to_time(col_start_frames[bounds], sr=sr, hop_length=hop)
    starts = np.unique(np.concatenate([[0.0], starts]))
    # Merge slivers shorter than 4 s into the neighbouring section.
    min_len = 4.0
    keep = [starts[0]]
    for s in starts[1:]:
        if s - keep[-1] >= min_len and duration - s >= min_len:
            keep.append(s)
    starts = np.array(keep)

    # Label segments: cluster segment-mean features so repeated choruses share a label.
    seg_feats = []
    col_times = librosa.frames_to_time(col_start_frames, sr=sr, hop_length=hop)
    ends = np.concatenate([starts[1:], [duration]])
    for s, e in zip(starts, ends):
        cols = np.where((col_times >= s - 1e-6) & (col_times < e - 1e-6))[0]
        seg_feats.append(data[:, cols].mean(axis=1) if len(cols) else data[:, 0])
    labels = list(range(len(starts)))
    try:
        from sklearn.cluster import AgglomerativeClustering

        n_lab = max(1, min(len(starts), int(np.ceil(len(starts) * 0.6))))
        if len(starts) > 2:
            labels = AgglomerativeClustering(n_clusters=n_lab).fit_predict(np.array(seg_feats)).tolist()
    except Exception:
        pass
    # Renumber labels in order of first appearance (0, 1, 2 ...).
    remap, out = {}, []
    for s, e, lab in zip(starts, ends, labels):
        remap.setdefault(lab, len(remap))
        out.append({"start": r3(s), "end": r3(e), "label": remap[lab]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("-o", "--out", default=None, help="output JSON path (default: <audio>.beatmap.json)")
    ap.add_argument("--sr", type=int, default=22050, help="analysis sample rate (default 22050)")
    ap.add_argument("--hop", type=int, default=512, help="hop length in samples (default 512 = ~23 ms @22.05k)")
    ap.add_argument("--start-bpm", type=float, default=120.0, help="tempo prior for beat tracking")
    ap.add_argument("--beats-per-bar", type=int, default=4, help="for the downbeat estimate (default 4)")
    ap.add_argument("--energy-rate", type=float, default=None,
                    help="energy samples per second (default: --fps if given, else 30)")
    ap.add_argument("--sections", type=int, default=None, help="number of sections (default: ~1 per 30 s, 2..10)")
    ap.add_argument("--no-sections", action="store_true", help="skip structural segmentation (faster)")
    ap.add_argument("--fps", type=float, default=None, help="also emit *_frames lists at this video frame rate")
    ap.add_argument("--ffmpeg", action="store_true", help="always decode through ffmpeg")
    args = ap.parse_args(argv)

    y, sr = load_audio(args.audio, args.sr, args.ffmpeg)
    hop = args.hop
    duration = float(librosa.get_duration(y=y, sr=sr))

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo, beat_frames = librosa.beat.beat_track(
        onset_envelope=onset_env, sr=sr, hop_length=hop, start_bpm=args.start_bpm, units="frames"
    )
    tempo = float(np.atleast_1d(tempo)[0])
    beat_frames = np.asarray(beat_frames, dtype=int)
    beats = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)

    onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, hop_length=hop, units="time")

    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    # Low-frequency energy (kick/bass) for the downbeat heuristic.
    S = np.abs(librosa.stft(y, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr)
    low_env = S[freqs < 150].sum(axis=0)
    downbeat_frames, phase = estimate_downbeats(beat_frames, onset_env, low_env, args.beats_per_bar)
    downbeats = librosa.frames_to_time(downbeat_frames, sr=sr, hop_length=hop)

    rate = args.energy_rate or args.fps or 30.0
    rms_t = librosa.times_like(rms, sr=sr, hop_length=hop)
    grid = np.arange(0.0, duration, 1.0 / rate)
    peak = float(rms.max()) or 1.0
    energy_vals = np.interp(grid, rms_t, rms / peak)
    energy = [{"t": r3(t), "rms": round(float(v), 4)} for t, v in zip(grid, energy_vals)]

    sections = []
    if not args.no_sections:
        try:
            sections = compute_sections(y, sr, hop, beat_frames, duration, args.sections)
        except Exception as exc:
            print(f"[beatmap] section analysis failed: {exc}", file=sys.stderr)

    out = {
        "source": os.path.basename(args.audio),
        "sr": int(sr),
        "hop_length": hop,
        "duration": r3(duration),
        "tempo": round(tempo, 2),
        "beats": [r3(t) for t in beats],
        "downbeats_estimate": [r3(t) for t in downbeats],
        "downbeat_phase": phase,
        "beats_per_bar": args.beats_per_bar,
        "onsets": [r3(t) for t in onsets],
        "energy_rate": rate,
        "energy": energy,
        "sections": sections,
    }
    if args.fps:
        fps = args.fps
        to_f = lambda ts: [int(round(t * fps)) for t in ts]  # noqa: E731
        out["fps"] = fps
        out["duration_frames"] = int(round(duration * fps))
        out["beats_frames"] = to_f(out["beats"])
        out["downbeats_frames"] = to_f(out["downbeats_estimate"])
        out["onsets_frames"] = to_f(out["onsets"])
        out["sections_frames"] = [[int(round(s["start"] * fps)), int(round(s["end"] * fps))] for s in sections]

    path = args.out or os.path.splitext(args.audio)[0] + ".beatmap.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(
        f"[beatmap] {path}: tempo={tempo:.1f} BPM, {len(beats)} beats, {len(onsets)} onsets, "
        f"{len(sections)} sections, {duration:.1f}s"
    )


if __name__ == "__main__":
    main()
