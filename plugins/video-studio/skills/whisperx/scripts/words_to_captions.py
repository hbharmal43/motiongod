#!/usr/bin/env python3
"""words_to_captions.py - turn WhisperX JSON (word-level, aligned) into caption files.

Outputs (pick any combination):
  --srt   captions.srt          one cue per caption page
  --ass   captions.ass          karaoke: one Dialogue per page, {\\k<cs>} per word
  --words words.json            flat [{"word","start","end"[,"speaker"]}] for Remotion/HyperFrames/web
  --pages pages.json            [{"start","end","text","words":[...]}] grouped caption pages

Grouping rules (a new page starts when ANY is hit):
  --max-chars N       page text would exceed N characters (default 32)
  --max-gap S         silence between words > S seconds (default 0.6)
  --max-duration S    page would last longer than S seconds (default 4.0)
  --max-words N       optional hard cap on words per page
  punctuation         previous word ends a sentence (. ! ?), unless --no-punct-break
  speaker change      when words carry a "speaker" label (whisperx --diarize)

Usage:
  python words_to_captions.py audio.json --srt out.srt --ass out.ass --words words.json --pages pages.json
  python words_to_captions.py audio.json --ass out.ass --max-chars 20 --kf --font "Inter" --size 64

Words WhisperX could not align (e.g. "2014", "£13.60") have no start/end; their times are
interpolated from neighbours so nothing is dropped. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

SENTENCE_END = re.compile(r"[.!?\u2026\u3002\uff01\uff1f]['\")\]]*$")


# ---------------------------------------------------------------- loading
def load_words(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    words: list[dict] = []
    segs = data.get("segments") if isinstance(data, dict) else None
    if segs and any("words" in s for s in segs):
        for s in segs:
            seg_words = s.get("words") or []
            for w in seg_words:
                item = {"word": str(w.get("word", "")).strip(), "start": w.get("start"), "end": w.get("end")}
                spk = w.get("speaker", s.get("speaker"))
                if spk is not None:
                    item["speaker"] = spk
                words.append(item)
            if not seg_words and s.get("text"):  # unaligned segment: spread text over its span
                toks = s["text"].split()
                span = (s["end"] - s["start"]) / max(1, len(toks))
                for i, t in enumerate(toks):
                    words.append({"word": t, "start": s["start"] + i * span, "end": s["start"] + (i + 1) * span})
    elif isinstance(data, dict) and data.get("word_segments"):
        words = [{"word": str(w.get("word", "")).strip(), "start": w.get("start"), "end": w.get("end")}
                 for w in data["word_segments"]]
    elif isinstance(data, list):  # already a flat words list
        words = [dict(w) for w in data]
    else:
        sys.exit("No word timings found. Run whisperx WITH alignment (no --no_align) and -f json.")
    words = [w for w in words if w["word"]]
    fill_missing_times(words)
    return words


def fill_missing_times(words: list[dict]) -> None:
    """Interpolate start/end for words WhisperX could not align."""
    n = len(words)
    if any("speaker" in w for w in words):  # unaligned words get no speaker: inherit a neighbour's
        last = next((w["speaker"] for w in words if "speaker" in w), None)
        for w in words:
            last = w.setdefault("speaker", last)
    for i, w in enumerate(words):
        if w.get("start") is None:
            prev_end = next((words[j]["end"] for j in range(i - 1, -1, -1) if words[j].get("end") is not None), 0.0)
            w["start"] = prev_end
        if w.get("end") is None:
            nxt = next((words[j]["start"] for j in range(i + 1, n) if words[j].get("start") is not None), None)
            w["end"] = nxt if nxt is not None and nxt > w["start"] else w["start"] + 0.3
        w["start"], w["end"] = float(w["start"]), float(max(w["end"], w["start"] + 0.01))


# ---------------------------------------------------------------- grouping
def group_pages(words, max_chars=32, max_gap=0.6, max_duration=4.0, max_words=None, punct_break=True):
    pages, cur = [], []
    for w in words:
        if cur:
            prev = cur[-1]
            text_len = len(" ".join(x["word"] for x in cur)) + 1 + len(w["word"])
            brk = (
                text_len > max_chars
                or w["start"] - prev["end"] > max_gap
                or w["end"] - cur[0]["start"] > max_duration
                or (max_words and len(cur) >= max_words)
                or (punct_break and SENTENCE_END.search(prev["word"]))
                or (w.get("speaker") != prev.get("speaker"))
            )
            if brk:
                pages.append(cur)
                cur = []
        cur.append(w)
    if cur:
        pages.append(cur)
    return [
        {
            "start": round(p[0]["start"], 3),
            "end": round(p[-1]["end"], 3),
            "text": " ".join(x["word"] for x in p),
            **({"speaker": p[0]["speaker"]} if "speaker" in p[0] else {}),
            "words": [{**x, "start": round(x["start"], 3), "end": round(x["end"], 3)} for x in p],
        }
        for p in pages
    ]


def apply_linger(pages, linger: float):
    """Hold each page a little after its last word, without overlapping the next page."""
    for i, p in enumerate(pages):
        limit = pages[i + 1]["start"] if i + 1 < len(pages) else p["end"] + linger
        p["end"] = round(min(p["end"] + linger, limit), 3)
    return pages


def split_two_lines(words: list[str], line_chars: int) -> list[list[str]]:
    text = " ".join(words)
    if len(text) <= line_chars or len(words) < 2:
        return [words]
    best, best_diff = 1, 10**9
    for k in range(1, len(words)):
        a, b = len(" ".join(words[:k])), len(" ".join(words[k:]))
        if abs(a - b) < best_diff:
            best, best_diff = k, abs(a - b)
    return [words[:best], words[best:]]


# ---------------------------------------------------------------- writers
def ts_srt(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ts_ass(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def write_srt(pages, path, line_chars):
    out = []
    for i, p in enumerate(pages, 1):
        lines = split_two_lines([w["word"] for w in p["words"]], line_chars)
        out.append(f"{i}\n{ts_srt(p['start'])} --> {ts_srt(p['end'])}\n" + "\n".join(" ".join(l) for l in lines) + "\n")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))


def ass_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def ass_color(hex_rgb: str, alpha: int = 0) -> str:
    """'#RRGGBB' -> ASS '&HAABBGGRR'."""
    h = hex_rgb.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def write_ass(pages, path, a):
    tag = "\\kf" if a.kf else "\\k"
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {a.width}
PlayResY: {a.height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,{a.font},{a.size},{ass_color(a.highlight)},{ass_color(a.color)},{ass_color('#000000')},{ass_color('#000000', 0x80)},-1,0,0,0,100,100,0,0,1,{a.outline},0,2,60,60,{a.margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for p in pages:
        words = p["words"]
        split = split_two_lines([w["word"] for w in words], a.line_chars)
        break_after = len(split[0]) - 1 if len(split) == 2 else -1
        cursor = p["start"]
        parts = []
        for idx, w in enumerate(words):
            gap = int(round((w["start"] - cursor) * 100))
            if gap > 0:
                parts.append(f"{{{tag}{gap}}}")  # silent lead-in, nothing highlighted
            dur = max(1, int(round((w["end"] - max(w["start"], cursor)) * 100)))
            sep = "\\N" if idx == break_after else (" " if idx < len(words) - 1 else "")
            parts.append(f"{{{tag}{dur}}}{ass_escape(w['word'])}{sep}")
            cursor = max(cursor, w["end"])
        name = str(p.get("speaker", ""))
        lines.append(f"Dialogue: 0,{ts_ass(p['start'])},{ts_ass(p['end'])},Karaoke,{name},0,0,0,,{''.join(parts)}")
    with open(path, "w", encoding="utf-8-sig") as fh:
        fh.write(header + "\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", help="WhisperX output JSON (aligned)")
    ap.add_argument("--srt")
    ap.add_argument("--ass")
    ap.add_argument("--words", help="flat words JSON path")
    ap.add_argument("--pages", help="grouped pages JSON path")
    ap.add_argument("--max-chars", type=int, default=32)
    ap.add_argument("--max-gap", type=float, default=0.6)
    ap.add_argument("--max-duration", type=float, default=4.0)
    ap.add_argument("--max-words", type=int, default=None)
    ap.add_argument("--no-punct-break", action="store_true")
    ap.add_argument("--linger", type=float, default=0.2, help="seconds to hold a page after its last word")
    ap.add_argument("--line-chars", type=int, default=999, help="split a page into 2 balanced lines above this")
    ap.add_argument("--upper", action="store_true", help="UPPERCASE all caption text")
    # ASS styling
    ap.add_argument("--kf", action="store_true", help="use \\kf (smooth sweep) instead of \\k (instant per word)")
    ap.add_argument("--font", default="Arial")
    ap.add_argument("--size", type=int, default=72)
    ap.add_argument("--color", default="#FFFFFF", help="text colour before it is spoken")
    ap.add_argument("--highlight", default="#FFD400", help="colour once spoken")
    ap.add_argument("--outline", type=int, default=4)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--margin-v", type=int, default=120)
    a = ap.parse_args(argv)

    if not any([a.srt, a.ass, a.words, a.pages]):
        ap.error("give at least one of --srt --ass --words --pages")

    words = load_words(a.json)
    if a.upper:
        for w in words:
            w["word"] = w["word"].upper()
    pages = group_pages(words, a.max_chars, a.max_gap, a.max_duration, a.max_words, not a.no_punct_break)
    pages = apply_linger(pages, a.linger)

    if a.words:
        flat = [{k: (round(v, 3) if k in ("start", "end") else v) for k, v in w.items()} for w in words]
        with open(a.words, "w", encoding="utf-8") as fh:
            json.dump(flat, fh, ensure_ascii=False, indent=1)
    if a.pages:
        with open(a.pages, "w", encoding="utf-8") as fh:
            json.dump(pages, fh, ensure_ascii=False, indent=1)
    if a.srt:
        write_srt(pages, a.srt, a.line_chars)
    if a.ass:
        write_ass(pages, a.ass, a)
    print(f"[captions] {len(words)} words -> {len(pages)} pages", file=sys.stderr)


if __name__ == "__main__":
    main()
