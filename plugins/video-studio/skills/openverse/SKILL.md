---
name: openverse
description: Search the Openverse API for openly licensed music, sound effects and images, filter by license (commercial use, modification), category, source, length or aspect ratio, download them, and keep a CREDITS.txt with correct attribution. Use when a video needs free or Creative Commons music, SFX, stock photos or textures, when asked for "royalty-free" or "CC0" assets, or when you must attribute media in a render.
---

# openverse: openly licensed sound and images for scenes

Openverse (run by WordPress.org) indexes hundreds of millions of CC-licensed and public-domain
works. For audio the sources are **freesound** (SFX), **jamendo** (music) and
**wikimedia_audio**; images come from Flickr, Wikimedia Commons, museums and others.
The API needs no key for normal use.

- API base: `https://api.openverse.org/v1/` (interactive docs at that URL; OpenAPI schema at `https://api.openverse.org/v1/schema/`)
- Docs: https://docs.openverse.org . Terms: https://docs.openverse.org/terms_of_service.html (no scraping or bulk download)

**Openverse does not verify licenses.** It reports what the source says. You are responsible
for checking the license on the source page (`foreign_landing_url`) and for attributing it.

## Fast path: `scripts/fetch_media.py`

Standard library only. It searches, downloads N files, and **appends one attribution line per
file to `CREDITS.txt`** plus full metadata to `credits.json` in the output folder.

```bash
# Music bed: commercial use + modification allowed (the default license filter)
python scripts/fetch_media.py "upbeat electronic" --type audio --category music -n 3 --out assets/music

# Short SFX (freesound has most SFX; see pitfalls about category=sound_effect)
python scripts/fetch_media.py "whoosh" --type audio --source freesound --length shortest --max-seconds 3 -n 5 --out assets/sfx

# Wide, large photos for backgrounds
python scripts/fetch_media.py "mountain sunrise" --type images --aspect-ratio wide --size large -n 4 --out assets/img

# No attribution legally required (still credited in CREDITS.txt)
python scripts/fetch_media.py "city night" --type images --license cc0,pdm -n 6 --out assets/img

# Preview without downloading
python scripts/fetch_media.py "rain ambience" --type audio --dry-run
```

| Flag | Maps to API param | Notes |
|---|---|---|
| `query` (positional) | `q` | Max 200 chars. Supports `+` AND, `\|` OR, `-` exclude, `"phrase"`, `prefix*` |
| `--type audio\|images` | endpoint | `/v1/audio/` or `/v1/images/` |
| `-n/--count` | | Files to download (default 3) |
| `--out` | | Folder; `CREDITS.txt` and `credits.json` go here (default `assets/openverse`) |
| `--license` | `license` | `by, by-sa, by-nd, by-nc, by-nc-sa, by-nc-nd, cc0, pdm, sampling+, nc-sampling+`. Overrides `--license-type` |
| `--license-type` | `license_type` | `all, all-cc, commercial, modification`. Default `commercial,modification` |
| `--category` | `category` | audio: `music, sound_effect, podcast, audiobook, news, pronunciation`; images: `photograph, illustration, digitized_artwork` |
| `--source` / `--excluded-source` | `source` / `excluded_source` | Comma lists; valid names from `/v1/audio/stats/` or `/v1/images/stats/` |
| `--extension` | `extension` | e.g. `mp3,ogg` or `jpg,png` |
| `--length` | `length` (audio) | `shortest, short, medium, long` (Openverse's duration buckets) |
| `--max-seconds` | (client-side) | Skips audio longer than N seconds, using the `duration` field |
| `--aspect-ratio` | `aspect_ratio` (images) | `square, tall, wide` |
| `--size` | `size` (images) | `small, medium, large` |
| `--page-size` | `page_size` | Anonymous max 20 |
| `--dry-run` | | List results only |

Auth for the script (optional): set `OPENVERSE_TOKEN`, or `OPENVERSE_CLIENT_ID` and
`OPENVERSE_CLIENT_SECRET` and it fetches a token itself. It prints the remaining rate-limit
headers after each search and retries on HTTP 429.

## The API directly

```bash
curl "https://api.openverse.org/v1/audio/?q=piano&category=music&license_type=commercial,modification&page_size=5"
curl "https://api.openverse.org/v1/images/?q=forest&license=cc0,pdm&aspect_ratio=wide&size=large"
curl "https://api.openverse.org/v1/audio/<id>/"           # one item
curl "https://api.openverse.org/v1/audio/stats/"          # sources and counts
```

Other endpoints: `/v1/{audio,images}/{id}/related/`, `/thumb/`, `/v1/audio/{id}/waveform/`
(peaks you can draw as an audio visualiser), `/v1/images/oembed/`, `/v1/rate_limit/` (with a token).

Other search params: `tags`, `title`, `creator` (field search, can't combine with `q`),
`mature` (default false), `filter_dead` (default true, drops 404 links), `peaks` (audio,
include waveform peaks). Params prefixed `unstable__` can change without notice; avoid them in scripts.

### Response fields that matter

```json
{
  "result_count": 240, "page_count": 120, "page_size": 2, "page": 1,
  "results": [{
    "id": "eab8a6e2-...", "title": "Deep Whoosh #1",
    "url": "https://cdn.freesound.org/previews/351/351256_2247456-hq.mp3",
    "creator": "Kinoton", "creator_url": "https://freesound.org/people/Kinoton/",
    "license": "cc0", "license_version": "1.0",
    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "attribution": "\"Deep Whoosh #1\" by Kinoton is marked with CC0 1.0. ...",
    "foreign_landing_url": "https://freesound.org/people/Kinoton/sounds/351256",
    "source": "freesound", "provider": "freesound", "filetype": "mp3",
    "duration": 3160, "category": null, "genres": null, "tags": [...]
  }]
}
```

- `url` is the file to download. `foreign_landing_url` is the page to cite and to check the license on.
- `attribution` is a ready-made TASL string (Title, Author, Source, License). Use it verbatim.
- Audio `duration` is in **milliseconds**. Images have `width`/`height`; `filetype` can be `null`
  (the script then guesses the extension from the URL or Content-Type).

## Rate limits and registering for a token

Anonymous use is enough for most work. Limits seen in response headers (Dec 2026):
`x-ratelimit-limit-anon_burst: 100/min`, `x-ratelimit-limit-anon_sustained: 1000/day`, plus an
`anon_search` bucket. Anonymous `page_size` is capped at 20, and the total depth of results for
one query is limited (about 240 results seen). Too many requests return **429**. Registered apps
get somewhat higher limits and may use larger pages.

Register once (client_credentials OAuth2):

```bash
# 1. Register: returns client_id and client_secret ONCE. Store them securely.
curl -X POST -H "Content-Type: application/json" \
  -d '{"name": "My video pipeline", "description": "Fetching CC media for videos", "email": "you@example.com"}' \
  https://api.openverse.org/v1/auth_tokens/register/
# 2. Click the verification link sent by email (until then you get anonymous limits).
# 3. Exchange for an access token (form-encoded only). Tokens expire (expires_in, seconds); request a new one when they do.
curl -X POST -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=$OPENVERSE_CLIENT_ID&client_secret=$OPENVERSE_CLIENT_SECRET" \
  https://api.openverse.org/v1/auth_tokens/token/
# 4. Use it
curl -H "Authorization: Bearer $OPENVERSE_TOKEN" "https://api.openverse.org/v1/audio/?q=test"
curl -H "Authorization: Bearer $OPENVERSE_TOKEN" https://api.openverse.org/v1/rate_limit/
```

The `name` must be unique across all Openverse apps. Never commit the client secret or token.

## License compliance

Choose licenses by **how the video will be used**:

| License | Commercial video | Edit/cut/sync it | Attribution | Watch out |
|---|---|---|---|---|
| `cc0`, `pdm` | yes | yes | not required (do it anyway) | PDM: public domain may differ by country |
| `by` | yes | yes | **required** | |
| `by-sa` | yes | yes | **required** | ShareAlike: your adaptation may need the same license. Avoid for client work unless that's acceptable |
| `by-nd` | yes | **no** | required | Cutting, looping or syncing music to picture is arguably an adaptation. Avoid |
| `by-nc*` | **no** | depends | required | Monetised YouTube, ads and client work count as commercial |
| `sampling+`, `nc-sampling+` | limited | sampling only | required | Legacy licenses. Read the terms before use |

- The default `--license-type commercial,modification` keeps only licenses that allow **both**
  commercial use and adaptation (by, by-sa, cc0, pdm in practice). That is the safe default for videos.
- **Attribution format:** title, creator, source link, license name with link. Put `CREDITS.txt`
  content in the video description, an end card, or both. Keep `credits.json` with the project.
- Check the source page: licenses on Flickr/Jamendo can change, and some uploads are mislabelled.
  Skip anything that looks like a commercial recording or a trademark/logo.
- Recognisable people in photos may need model releases for commercial use. The CC license doesn't cover that.
- Jamendo tracks are often `by-nc-*`: fine for personal videos, not for commercial use.

## Pitfalls

- `category=sound_effect` is sparsely tagged (freesound items often have `category: null`), so
  it can return nothing. For SFX use `--source freesound` plus `--length shortest` or `--max-seconds`.
- `license` and `license_type` together narrow further. The script sends only `--license` when both are given.
- Freesound `url` is usually an MP3 **preview** (good enough for most videos). The original file
  needs the Freesound site/account.
- Default `filter_dead=true` hides dead links, but downloads can still fail. The script skips them and keeps going.
- Searching the same words again gives the same results. Vary the query or use `--source` to diversify.
- Some image URLs (Flickr) serve ~1024 px. Use `--size large` and check `width`/`height` before using one as a 4K background.

## Hands off to

- `video-studio:librosa` — beat map the downloaded music (`beatmap.py song.mp3 --fps 30`).
- `video-studio:ffmpeg` — normalise loudness, trim and fade SFX, mux the music bed, add the credits card.
- `video-studio:whisperx` — captions for VO laid over the music.
- `remotion` / `hyperframes` plugins — place files with `<Audio>`/`<Img>`-style components and show credits.
- `video-studio:manim`, `video-studio:three-quarks`, `video-studio:react-postprocessing` — use images as textures and backgrounds.
- `video-studio:tweakpane` — tune SFX volume and offsets live.
- `video-studio:effectcraft` — composite image plates.
- `video-studio:video-studio` — overall pipeline router.

Source & license: [Openverse API](https://api.openverse.org/v1/) by WordPress.org ([WordPress/openverse](https://github.com/WordPress/openverse), MIT). Every media item has its own license, given in its `license` and `license_url` fields. `scripts/fetch_media.py` is original to this repo.
