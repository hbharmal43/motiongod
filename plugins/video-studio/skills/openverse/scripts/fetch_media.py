#!/usr/bin/env python3
"""fetch_media.py - search Openverse for openly licensed audio or images, download N results,
and record attribution in CREDITS.txt (+ credits.json) next to the files.

Examples:
  python fetch_media.py "upbeat electronic" --type audio --category music -n 3 --out assets/music
  python fetch_media.py "whoosh" --type audio --source freesound --length shortest -n 5 --out assets/sfx
  python fetch_media.py "mountain sunrise" --type images --aspect-ratio wide --size large -n 4 --out assets/img
  python fetch_media.py "city night" --type images --license cc0,pdm -n 6 --out assets/img   # no attribution required
  python fetch_media.py "rain" --type audio --dry-run          # just list what would be fetched

Defaults to --license-type commercial,modification (both conditions: allows commercial use AND
derivatives, i.e. excludes NC and ND licenses). Override only if you know the video's use allows it.

Auth (optional): anonymous works (page_size <= 20, ~100 req/min, ~1000/day as observed in
response headers). For higher limits set OPENVERSE_TOKEN, or OPENVERSE_CLIENT_ID +
OPENVERSE_CLIENT_SECRET (the script exchanges them for a token via client_credentials).

Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.openverse.org/v1"
UA = "video-studio-fetch-media/1.0 (+https://docs.openverse.org)"
AUDIO_EXT = {"mp3", "ogg", "oga", "wav", "flac", "m4a", "aac", "opus", "mid", "midi"}
IMAGE_EXT = {"jpg", "jpeg", "png", "gif", "webp", "svg", "tif", "tiff", "bmp"}


def http(url: str, *, data: bytes | None = None, headers: dict | None = None, timeout=60, retries=3):
    h = {"User-Agent": UA, **(headers or {})}
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read(), resp.headers
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                wait = int(e.headers.get("Retry-After", "0") or 0) or 10 * (attempt + 1)
                print(f"[openverse] 429 rate limited, waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            body = e.read().decode("utf-8", "replace")[:500]
            raise SystemExit(f"HTTP {e.code} for {url}\n{body}")
        except urllib.error.URLError as e:
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise SystemExit(f"Network error for {url}: {e}")
    raise SystemExit("unreachable")


def get_token() -> str | None:
    tok = os.environ.get("OPENVERSE_TOKEN")
    if tok:
        return tok
    cid, secret = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if not (cid and secret):
        return None
    body = urllib.parse.urlencode(
        {"grant_type": "client_credentials", "client_id": cid, "client_secret": secret}
    ).encode()
    raw, _ = http(f"{API}/auth_tokens/token/", data=body,
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(raw)["access_token"]


def search(kind: str, params: dict, token: str | None) -> dict:
    q = {k: v for k, v in params.items() if v not in (None, "", False)}
    url = f"{API}/{kind}/?{urllib.parse.urlencode(q)}"
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    raw, hdrs = http(url, headers=headers)
    remaining = [f"{k}={v}" for k, v in hdrs.items() if k.lower().startswith("x-ratelimit-available")]
    if remaining:
        print(f"[openverse] rate limit left: {', '.join(remaining)}", file=sys.stderr)
    return json.loads(raw)


def slug(s: str, n=48) -> str:
    s = re.sub(r"[^\w\-]+", "_", s or "untitled", flags=re.UNICODE).strip("_")
    return (s[:n] or "untitled").lower()


def pick_ext(item: dict, kind: str, content_type: str | None) -> str:
    allowed = AUDIO_EXT if kind == "audio" else IMAGE_EXT
    ft = (item.get("filetype") or "").lower().lstrip(".")
    if ft in allowed:
        return ft
    path_ext = os.path.splitext(urllib.parse.urlparse(item.get("url", "")).path)[1].lower().lstrip(".")
    if path_ext in allowed:
        return path_ext
    if content_type:
        guess = mimetypes.guess_extension(content_type.split(";")[0].strip()) or ""
        if guess.lstrip(".") in allowed:
            return guess.lstrip(".")
    return "mp3" if kind == "audio" else "jpg"


def license_label(item: dict) -> str:
    lic = (item.get("license") or "").lower()
    ver = item.get("license_version") or ""
    if lic == "cc0":
        return "CC0 1.0"
    if lic == "pdm":
        return "Public Domain Mark 1.0"
    return f"CC {lic.upper()} {ver}".strip()


def credit_line(item: dict, filename: str) -> str:
    # Openverse's ready-made "attribution" string is TASL-complete (Title, Author, Source, License).
    attribution = item.get("attribution") or (
        f'"{item.get("title") or "Untitled"}" by {item.get("creator") or "Unknown"} '
        f'is licensed under {license_label(item)} ({item.get("license_url") or ""}).'
    )
    src = item.get("foreign_landing_url") or item.get("url")
    return f"{filename}: {attribution} Source: {src} (via Openverse, provider: {item.get('source')})"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", help="search text (max 200 chars). Supports + | - \"phrase\" * syntax")
    ap.add_argument("--type", choices=["audio", "images"], default="audio")
    ap.add_argument("-n", "--count", type=int, default=3, help="files to download")
    ap.add_argument("--out", default="assets/openverse", help="download folder (CREDITS.txt goes here)")
    ap.add_argument("--license", help="comma list: by,by-sa,cc0,pdm,by-nc,by-nd,by-nc-sa,by-nc-nd,sampling+,nc-sampling+")
    ap.add_argument("--license-type", default="commercial,modification",
                    help="comma list of all,all-cc,commercial,modification (default: commercial,modification)")
    ap.add_argument("--category", help="audio: music,sound_effect,podcast,audiobook,news,pronunciation | "
                                       "images: photograph,illustration,digitized_artwork")
    ap.add_argument("--source", help="comma list of sources (see /v1/<type>/stats/), e.g. freesound,jamendo")
    ap.add_argument("--excluded-source")
    ap.add_argument("--extension", help="comma list, e.g. mp3,ogg or jpg,png")
    ap.add_argument("--length", help="audio only: shortest,short,medium,long")
    ap.add_argument("--max-seconds", type=float, help="audio only: skip results longer than this (client-side)")
    ap.add_argument("--aspect-ratio", help="images only: square,tall,wide")
    ap.add_argument("--size", help="images only: small,medium,large")
    ap.add_argument("--page-size", type=int, default=20, help="results per request (anonymous max 20)")
    ap.add_argument("--dry-run", action="store_true", help="list results without downloading")
    a = ap.parse_args(argv)

    kind = a.type
    if kind == "images" and (a.length or a.max_seconds):
        ap.error("--length/--max-seconds are audio-only")
    if kind == "audio" and (a.aspect_ratio or a.size):
        ap.error("--aspect-ratio/--size are image-only")

    token = get_token()
    params = {
        "q": a.query[:200],
        "license": a.license,
        "license_type": None if a.license else a.license_type,  # explicit licenses win
        "category": a.category,
        "source": a.source,
        "excluded_source": a.excluded_source,
        "extension": a.extension,
        "length": a.length if kind == "audio" else None,
        "aspect_ratio": a.aspect_ratio if kind == "images" else None,
        "size": a.size if kind == "images" else None,
        "page_size": max(1, a.page_size if token else min(a.page_size, 20)),  # anon max is 20
        "page": 1,
    }

    os.makedirs(a.out, exist_ok=True)
    credits_txt = os.path.join(a.out, "CREDITS.txt")
    credits_json = os.path.join(a.out, "credits.json")
    existing = []
    if os.path.exists(credits_json):
        try:
            existing = json.load(open(credits_json, encoding="utf-8"))
        except Exception:
            existing = []
    have_ids = {e.get("id") for e in existing}

    got, new_entries = 0, []
    while got < a.count:
        data = search(kind, params, token)
        results = data.get("results", [])
        if not results:
            break
        for item in results:
            if got >= a.count:
                break
            if item.get("id") in have_ids:
                continue
            dur_ms = item.get("duration")
            if a.max_seconds and dur_ms and dur_ms / 1000.0 > a.max_seconds:
                continue
            base = f"{slug(item.get('title'))}_{item['id'][:8]}"
            extra = f"{(dur_ms or 0) / 1000:.1f}s" if kind == "audio" else f"{item.get('width')}x{item.get('height')}"
            info = f"{license_label(item):<22} {item.get('source')}  {extra}"
            if a.dry_run:
                print(f"- {info} {item.get('title')!r} by {item.get('creator')}\n    {item.get('url')}")
                got += 1
                continue
            try:
                raw, hdrs = http(item["url"], timeout=120, retries=2)
            except SystemExit as e:
                print(f"[openverse] skip {item.get('id')}: {e}", file=sys.stderr)
                continue
            fname = f"{base}.{pick_ext(item, kind, hdrs.get('Content-Type'))}"
            with open(os.path.join(a.out, fname), "wb") as fh:
                fh.write(raw)
            entry = {
                "file": fname, "id": item.get("id"), "title": item.get("title"),
                "creator": item.get("creator"), "creator_url": item.get("creator_url"),
                "license": item.get("license"), "license_version": item.get("license_version"),
                "license_url": item.get("license_url"), "attribution": item.get("attribution"),
                "foreign_landing_url": item.get("foreign_landing_url"), "url": item.get("url"),
                "source": item.get("source"), "provider": item.get("provider"),
                "duration_ms": dur_ms, "width": item.get("width"), "height": item.get("height"),
                "query": a.query, "fetched": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            }
            new_entries.append(entry)
            have_ids.add(item.get("id"))
            with open(credits_txt, "a", encoding="utf-8") as fh:
                fh.write(credit_line(item, fname) + "\n")
            print(f"[openverse] saved {fname}  ({info.strip()})")
            got += 1
        if params["page"] >= data.get("page_count", 1):
            break
        params["page"] += 1

    if new_entries:
        with open(credits_json, "w", encoding="utf-8") as fh:
            json.dump(existing + new_entries, fh, ensure_ascii=False, indent=1)
    if got < a.count:
        print(f"[openverse] only {got}/{a.count} results matched; loosen filters or change the query",
              file=sys.stderr)
    if not a.dry_run and new_entries:
        print(f"[openverse] attribution appended to {credits_txt}. Ship it with the video "
              f"(description/end card) and check each license before publishing.")


if __name__ == "__main__":
    main()
