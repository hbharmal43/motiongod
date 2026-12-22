---
name: ffmpeg
description: Turn rendered animation into deliverable video files with FFmpeg and ffprobe - image sequences to H.264 MP4, ProRes 4444 / VP9 WebM with alpha, audio muxing, -14 LUFS loudness normalization, burned-in subtitles, concat, 9:16 / 1:1 / 16:9 reframing, GIFs, xfade transitions and frame extraction. Use when the user asks to encode, export, convert, compress, mux audio, normalize loudness, add captions, resize for TikTok/Reels/Shorts/YouTube, stitch clips, make a GIF, or inspect a video's duration/fps.
---

# ffmpeg: the export and finishing stage

Every engine in this repo (Manim, Remotion, HyperFrames, Three.js capture, Blender, EffectCraft) ends here or can. Recipes below are tested patterns from the official docs: https://ffmpeg.org/ffmpeg.html and https://ffmpeg.org/ffmpeg-filters.html. A longer cookbook is in [references/recipes.md](references/recipes.md).

## Install

```bash
# Windows
winget install Gyan.FFmpeg          # or: choco install ffmpeg / scoop install ffmpeg
# macOS
brew install ffmpeg
# Debian/Ubuntu
sudo apt install ffmpeg
ffmpeg -version && ffprobe -version
```

Check the build has what you need: `ffmpeg -hide_banner -encoders | grep -E "libx264|libvpx-vp9|prores_ks"` and `ffmpeg -hide_banner -filters | grep -E "subtitles|loudnorm|xfade"`. The `subtitles`/`ass` filters need a build with `--enable-libass` (standard in the packages above).

## Mental model

`ffmpeg [global] [input options] -i INPUT ... [output options] OUTPUT`

- Options apply to the **next** file. `-framerate 30 -i frames/%05d.png` is an input option; `-r 30 out.mp4` is an output option.
- `-vf` / `-af` filter one stream; `-filter_complex` builds a graph with labelled pads (`[0:v][1:v]xfade=...[v]`) and needs `-map` to pick outputs.
- `-c copy` remuxes without re-encoding (fast, lossless, but no filters).
- Add `-y` to overwrite without prompting in scripts; `-hide_banner -loglevel error -stats` for quiet logs.

## Minimal working example: image sequence to a web-safe MP4

```bash
ffmpeg -y -framerate 30 -i frames/frame_%05d.png \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -movflags +faststart out.mp4
```

- `-framerate 30` (input) tells FFmpeg how fast the stills play. Without it, image sequences default to 25 fps and your timing is wrong.
- `-r` (output) resamples the frame rate by dropping/duplicating frames. Use `-framerate` for sequences; use `-r` only to convert.
- `-crf` quality: 0 lossless ... 18 visually lossless ... 23 default ... 28 small. Lower is bigger.
- `-preset ultrafast ... medium (default) ... slow ... veryslow`: slower = smaller file at the same quality.
- `-pix_fmt yuv420p` is required for QuickTime/Safari/phones/social upload. PNG input would otherwise produce yuv444p which many players reject.
- `-movflags +faststart` moves the index to the front so the file streams before it fully downloads.
- Odd dimensions fail with yuv420p. Fix with `-vf "scale=trunc(iw/2)*2:trunc(ih/2)*2"`.
- Sequence starting at 1 or 1000? Add `-start_number 1000` before `-i`. Unpadded or irregular names: `-pattern_type glob -i "frames/*.png"` (not on Windows builds).

## Inspect before you touch it (ffprobe)

```bash
# duration in seconds
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 in.mp4
# fps, size, codec, pixel format of the first video stream
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames \
  -of json in.mp4
# exact frame count (decodes the file; slower)
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 in.mp4
# audio streams
ffprobe -v error -select_streams a -show_entries stream=index,codec_name,sample_rate,channels -of json in.mp4
```

`r_frame_rate` comes back as a fraction (`30000/1001` = 29.97).

## Alpha (transparent) masters

```bash
# ProRes 4444 with alpha (.mov) - editing/compositing master
ffmpeg -framerate 30 -i frames/%05d.png -c:v prores_ks -profile:v 4444 \
  -pix_fmt yuva444p10le out_alpha.mov

# VP9 WebM with alpha - for the web (<video> in Chrome/Firefox/Edge)
ffmpeg -framerate 30 -i frames/%05d.png -c:v libvpx-vp9 -pix_fmt yuva420p \
  -b:v 0 -crf 30 -row-mt 1 out_alpha.webm
```

H.264 MP4 has no alpha. ProRes profiles for `prores_ks`: `proxy`, `lt`, `standard`, `hq`, `4444`, `4444xq`. Safari needs HEVC-with-alpha instead of WebM; that requires Apple's VideoToolbox encoder (`hevc_videotoolbox` with `-alpha_quality`) on macOS only.

## Audio

```bash
# Mux a voiceover/music track onto a silent render; stop at the shorter one
ffmpeg -i video.mp4 -i music.wav -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k -shortest out.mp4

# Replace existing audio, keep video bit-exact
ffmpeg -i video.mp4 -i vo.wav -map 0:v -map 1:a -c:v copy -c:a aac out.mp4

# Mix VO over music with music ducked to 25 %
ffmpeg -i video.mp4 -i vo.wav -i music.mp3 -filter_complex \
  "[2:a]volume=0.25[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out.mp4

# Start the music 1.5 s into the video
ffmpeg -i video.mp4 -itsoffset 1.5 -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest out.mp4
```

`-shortest` ends the output with the shortest stream. Without explicit `-map`, FFmpeg picks one "best" video and one audio stream, which may not be the ones you mean.

### Loudness normalization to -14 LUFS (YouTube/Spotify/TikTok target)

One pass (fine for most deliveries):

```bash
ffmpeg -i in.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k out.mp4
```

Two pass (accurate, linear gain): measure, then feed the numbers back.

```bash
ffmpeg -hide_banner -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# read input_i, input_tp, input_lra, input_thresh, target_offset from the JSON, then:
ffmpeg -i in.mp4 -c:v copy -af \
 "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-20.3:measured_TP=-3.1:measured_LRA=6.2:measured_thresh=-30.6:offset=0.4:linear=true" \
 -ar 48000 -c:a aac -b:a 192k out.mp4
```

loudnorm upsamples to 192 kHz internally, so always set `-ar 48000` (or 44100) on the output.

## Captions: burn subtitles into the picture

```bash
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:force_style='FontName=Inter,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=60'" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy out.mp4

# Styled karaoke/word-highlight captions authored as .ass (e.g. generated from whisperx words)
ffmpeg -i in.mp4 -vf "ass=captions.ass" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy out.mp4

# Custom font folder
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:fontsdir=./fonts" ...
```

- ASS colours are `&HAABBGGRR` (alpha first, then **blue-green-red**, alpha 00 = opaque).
- `Alignment` uses numpad layout: 2 bottom-centre, 8 top-centre, 5 middle.
- Windows paths inside the filter need escaping: `subtitles='C\:/work/captions.srt'`. Easiest: `cd` into the folder and use a bare filename.
- Soft (toggleable) subs instead: `-i in.mp4 -i subs.srt -map 0 -map 1 -c copy -c:s mov_text out.mp4`.

## Reframe for platforms

```bash
# Fit inside 1080x1920 (9:16) with letterbox/pillarbox bars
-vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
# Fill 9:16 by centre-cropping (no bars)
-vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
# 1:1 square, cropped
-vf "scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080,setsar=1"
# 16:9 1080p fit
-vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1"
# Blurred-background vertical from a 16:9 source
-filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]" -map "[v]" -map 0:a?
```

Use `-2` in `scale` for "keep aspect, round to an even number". Better still: render natively at the target aspect in the engine; reframing is the fallback.

## Join clips

**Concat demuxer** (same codec/size/fps/timebase, no re-encode):

```bash
# list.txt
file 'scene01.mp4'
file 'scene02.mp4'
file 'scene03.mp4'
```
```bash
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
```

`-safe 0` allows absolute or unusual paths. If the clips differ in any encoding parameter, drop `-c copy` and re-encode (`-c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac`), or use the `concat` filter.

**xfade transitions** (re-encodes; both inputs need the same size, pixel format, frame rate and timebase):

```bash
# A is 5 s long; 1 s crossfade starting at 4 s
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
 "[0:v][1:v]xfade=transition=fade:duration=1:offset=4,format=yuv420p[v];[0:a][1:a]acrossfade=d=1[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 18 out.mp4
```

`offset` = (sum of previous clip durations) - (sum of previous transition durations) - this transition's duration. Get durations from ffprobe. Transitions include `fade fadeblack fadewhite dissolve wipeleft wiperight wipeup wipedown slideleft slideright slideup slidedown smoothleft smoothright circleopen circleclose circlecrop rectcrop radial pixelize diagtl diagtr diagbl diagbr hlslice hrslice vuslice vdslice hblur fadegrays distance`, and `custom` with an `expr`. Normalize inputs first if needed: `fps=30,scale=1920:1080,format=yuv420p,settb=AVTB`.

## GIF (high quality, two-step palette)

```bash
ffmpeg -i in.mp4 -vf "fps=15,scale=640:-1:flags=lanczos,palettegen=stats_mode=diff" -y palette.png
ffmpeg -i in.mp4 -i palette.png -lavfi "fps=15,scale=640:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" -y out.gif
```

Keep GIFs short, small (<= 640 px) and low fps (12-15). Add `-loop 0` (default, infinite) or `-loop -1` (play once). For the web, a muted autoplay MP4/WebM is far smaller than a GIF.

## Extract frames for analysis or review

```bash
ffmpeg -i in.mp4 -vf fps=1 shots/frame_%04d.png                 # 1 frame per second
ffmpeg -ss 00:00:04.500 -i in.mp4 -frames:v 1 still.png         # single frame at 4.5 s (fast seek)
ffmpeg -i in.mp4 -vf "select='gt(scene,0.3)'" -fps_mode vfr cuts_%03d.png   # scene changes
ffmpeg -i in.mp4 -vf "fps=2,scale=320:-1,tile=6x4" -frames:v 1 contact.png   # contact sheet
```

Put `-ss` before `-i` for fast keyframe seek, after `-i` for frame-exact seek (slower). Use these PNGs to let a vision model review timing, compare against a reference, or rebuild an animation frame by frame.

## Trim, speed, loop

```bash
ffmpeg -ss 2 -to 7 -i in.mp4 -c:v libx264 -crf 18 -c:a aac clip.mp4        # re-encode = frame accurate
ffmpeg -i in.mp4 -vf "setpts=0.5*PTS" -af "atempo=2.0" fast.mp4           # 2x speed
ffmpeg -stream_loop 3 -i loop.mp4 -c copy looped.mp4                       # play 4 times
```

## Delivery presets

| Target | Video | Audio |
|---|---|---|
| YouTube / general web | `-c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart` | `-c:a aac -b:a 192k -ar 48000`, loudnorm -14 |
| TikTok / Reels / Shorts | same, 1080x1920, 30 fps, keep under the platform's length/size limit | same |
| Smaller H.265 | `-c:v libx265 -crf 22 -tag:v hvc1 -pix_fmt yuv420p` (`hvc1` tag for Apple playback) | `-c:a aac` |
| Editing master | `-c:v prores_ks -profile:v hq` (or `4444` for alpha) | `-c:a pcm_s16le` |
| Web with alpha | `-c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30` | `-c:a libopus` |

## Common pitfalls

- Image sequence plays at the wrong speed: you used `-r` instead of input `-framerate`.
- "height not divisible by 2": scale to even dimensions.
- Video plays in VLC but not QuickTime/phones: missing `-pix_fmt yuv420p`, or HEVC without `-tag:v hvc1`.
- Audio longer than video leaves a frozen last frame: add `-shortest`, or trim audio.
- `-c copy` with `-vf`: filters require re-encoding; FFmpeg errors out.
- `-ss` + `-c copy` cuts on keyframes only, so the start is imprecise.
- Concat demuxer glitches or desync: inputs differ in codec, resolution, fps, timebase or audio layout. Re-encode or use the `concat` filter.
- `xfade` errors about mismatched inputs: normalize fps, size, `format` and `settb` on both legs first.
- Shell quoting: on Windows PowerShell use double quotes around filtergraphs and escape inner quotes carefully; Git Bash and POSIX shells are simpler.
- Colour shift after RGB to YUV: for strict colour, add `-colorspace bt709 -color_primaries bt709 -color_trc bt709` and `scale=out_color_matrix=bt709`.

## Hands off to

- `video-studio` - the router; decides when the finish stage runs and which deliverables are needed.
- `manim`, `effectcraft` - engines that produce the frames or masters you encode here (Manim `-t` MOV / PNG sequences, EffectCraft render queue).
- `whisperx` - produces the `.srt` / word-timed `.ass` captions burned in above.
- `librosa` - beat times for cut points and `xfade` offsets.
- `openverse` - CC-licensed music and SFX to mux in (keep the attribution).
- `three-quarks`, `react-postprocessing`, `tweakpane` - browser-rendered scenes; capture frames there, encode here.

Source & license: FFmpeg, https://github.com/FFmpeg/FFmpeg (LGPL-2.1-or-later, with optional GPL components such as libx264/libx265 that make a build GPL). Docs: https://ffmpeg.org/documentation.html. This skill is an independent usage guide.
