# FFmpeg recipes (extended)

Companion to `../SKILL.md`. Each block is a complete command. Replace file names; keep the option order (input options before their `-i`).

## Stills and slideshows

```bash
# One still + audio -> video the length of the audio (podcast card, music visual)
ffmpeg -loop 1 -framerate 30 -i cover.png -i track.mp3 -c:v libx264 -tune stillimage -crf 20 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart card.mp4

# Slideshow with per-image durations (concat demuxer; repeat the last file without duration)
# slides.txt
#   file 'a.png'
#   duration 3
#   file 'b.png'
#   duration 2.5
#   file 'c.png'
#   duration 4
#   file 'c.png'
ffmpeg -f concat -safe 0 -i slides.txt -vf "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -crf 18 slideshow.mp4
```

## Fades

```bash
# 0.5 s fade in from black, 0.8 s fade out at the end of a 10 s clip (video + audio)
ffmpeg -i in.mp4 -vf "fade=t=in:st=0:d=0.5,fade=t=out:st=9.2:d=0.8" \
  -af "afade=t=in:st=0:d=0.5,afade=t=out:st=9.2:d=0.8" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac out.mp4
```

Fade-out start = duration - fade length; get duration with ffprobe.

## Overlays, watermarks, text

```bash
# Logo bottom-right with 40 px margin
ffmpeg -i in.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-40:H-h-40" -c:a copy out.mp4

# Composite an alpha render (ProRes 4444 / VP9 alpha / PNG sequence) over a background plate
ffmpeg -i plate.mp4 -i fg_alpha.mov -filter_complex "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p" \
  -c:v libx264 -crf 18 -c:a copy comp.mp4
# For VP9-alpha WebM input, force the libvpx decoder so alpha is read:  -c:v libvpx-vp9 -i fg_alpha.webm

# Simple text (needs a build with libfreetype; give an explicit font file)
ffmpeg -i in.mp4 -vf "drawtext=fontfile=Inter.ttf:text='Chapter 1':fontsize=64:fontcolor=white:x=(w-text_w)/2:y=h*0.1:enable='between(t,0,3)'" \
  -c:a copy out.mp4
```

## Audio utilities

```bash
ffmpeg -i in.mp4 -vn -c:a pcm_s16le -ar 48000 audio.wav          # extract audio (e.g. for whisperx/librosa)
ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 speech16k.wav                # mono 16 kHz for speech models
ffmpeg -i in.mp4 -an -c:v copy silent.mp4                         # drop audio
ffmpeg -i music.wav -af "atrim=0:30,afade=t=out:st=27:d=3" bed.wav  # 30 s bed with tail fade
ffmpeg -i in.wav -af "volume=-6dB" quieter.wav
ffmpeg -i in.mp4 -af ebur128 -f null -                            # measure loudness (prints LUFS summary)
```

## Waveform / spectrum visuals for music videos

```bash
ffmpeg -i track.mp3 -filter_complex "[0:a]showwaves=s=1920x300:mode=cline:colors=white,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 20 -c:a aac waves.mp4
ffmpeg -i track.mp3 -filter_complex "[0:a]showspectrum=s=1920x1080:mode=combined:slide=scroll,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 20 -c:a aac spectrum.mp4
```

## Multi-output from one master (16:9, 9:16, 1:1 in one pass)

```bash
ffmpeg -i master.mov -filter_complex \
 "[0:v]split=3[a][b][c];\
  [a]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[h];\
  [b]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p[v];\
  [c]scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080,setsar=1,format=yuv420p[s]" \
 -map "[h]" -map 0:a? -c:v libx264 -crf 18 -c:a aac -movflags +faststart out_16x9.mp4 \
 -map "[v]" -map 0:a? -c:v libx264 -crf 18 -c:a aac -movflags +faststart out_9x16.mp4 \
 -map "[s]" -map 0:a? -c:v libx264 -crf 18 -c:a aac -movflags +faststart out_1x1.mp4
```

`0:a?` maps audio only if present.

## Chaining several xfades

For clips A (6 s), B (5 s), C (7 s) with 1 s transitions: offsets are 5 (=6-1) and 9 (=6+5-1-1).

```bash
ffmpeg -i A.mp4 -i B.mp4 -i C.mp4 -filter_complex \
 "[0:v][1:v]xfade=transition=slideleft:duration=1:offset=5[ab];\
  [ab][2:v]xfade=transition=fade:duration=1:offset=9,format=yuv420p[v];\
  [0:a][1:a]acrossfade=d=1[aab];[aab][2:a]acrossfade=d=1[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac out.mp4
```

## Hardware encoders (faster previews)

Check availability with `ffmpeg -hide_banner -encoders`. Common names: `h264_nvenc` / `hevc_nvenc` (NVIDIA), `h264_qsv` (Intel), `h264_amf` (AMD), `h264_videotoolbox` / `hevc_videotoolbox` (macOS). Quality per bit is lower than `libx264 -preset slow`; use them for drafts, not final masters.

## Pipe frames straight from a renderer

```bash
# Any program that writes raw RGBA frames to stdout (headless browser capture, numpy, etc.)
my_renderer | ffmpeg -f rawvideo -pix_fmt rgba -s 1920x1080 -framerate 30 -i - \
  -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
# PNG frames on stdout
my_renderer | ffmpeg -f image2pipe -framerate 30 -i - -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
```

## Verification checklist before delivery

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,pix_fmt,r_frame_rate,sample_rate,channels -of json out.mp4
ffmpeg -i out.mp4 -af ebur128 -f null - 2>&1 | tail -12      # integrated loudness near -14 LUFS
ffmpeg -v error -i out.mp4 -f null -                          # decode check: no output means no errors
```
