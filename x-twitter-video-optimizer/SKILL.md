---
name: x-twitter-video-optimizer
description: Author, render, and encode videos for maximum visual clarity, pixel-grid sharpness, and bitrate retention on X (Twitter). Use both when building/recording videos from scratch (Remotion, Manim, Motion Canvas, Blender, After Effects, screen recordings, HTML/Canvas capture) AND when transcoding existing video files for X/Twitter.
---

# X (Twitter) High-Clarity Video Optimizer

## Overview

X re-encodes uploaded videos into specific HLS (`m3u8`) and progressive MP4 tiers, capping resolution at **1080p** and average video bitrate around **5.0–5.7 Mbps** (inside the `http-10368` / `avc1.640032` container tier).

Achieving razor-sharp clarity on X requires a two-part pipeline:
1. **Native 1:1 Canvas Authoring (No Scaling):** Build or capture the video directly at the exact target pixel dimensions and integer frame rate so vectors, fonts, and 1px UI lines snap cleanly to the pixel grid without resampling blur.
2. **Transcoder-Aligned Mastering:** Encode the final MP4 in `H.264 High@L5.0` (`yuv420p`) with a 2-second GOP and tuned psychovisual settings so X's transcoder does not crush fine detail.

---

## Phase 1: Native Authoring & Capture (Build at Target Spec First)

Whenever you are generating, animating, or recording a video, **produce the exact target dimensions and frame rate natively** rather than rendering at 4K/Retina or arbitrary window sizes and scaling down later. Even high-quality downscalers (`lanczos`) introduce sub-pixel interpolation across 1px lines and crisp typography.

### 1. Target Canvas Dimensions (1:1 Pixel Mapping)
Configure your project canvas, viewport, or composition to match X's exact native display ceilings:
- **Landscape (16:9):** `1920x1080` (Best for code, terminals, dashboards, and widescreen demos)
- **Square (1:1):** `1080x1080` (High feed real-estate on both desktop and mobile)
- **Vertical (4:5 or 9:16):** `1080x1350` or `1080x1920`
- **Rule:** Never author at odd or unaligned dimensions (e.g., `1728x1117` MacBook window crops or `2560x1440`) that force non-integer scaling into 1080p.

### 2. Native Frame Rate Selection (Lock Before Animating)
Set your composition or capture frame rate **before** rendering so motion curves and keyframes are evaluated on exact integer frames:
- **`24` fps (Exact `24/1` — Recommended Default):** Because X caps 1080p streams around ~5.7 Mbps regardless of frame rate, a `24 fps` video gets **~237 kilobits per frame** (2.5x more data per frame than `60 fps` at ~95 kb/frame). Use `24 fps` for maximum sharpness on textures, gradients, 3D renders, and typography.
- **`30` fps (Exact `30/1`):** Good middle ground for standard screen captures (~190 kilobits per frame).
- **`60` fps (Exact `60/1`):** Use **only** when rapid cursor movement or fast scrolling is the primary focus and worth sacrificing per-frame texture density.
- **Never use fractional NTSC rates** (`23.976` or `29.97` fps) when authoring for web.

### 3. Tool-Specific Authoring Settings
- **Programmatic Video (Remotion / Motion Canvas / Manim / Three.js / Playwright):**
  - Set `width: 1920`, `height: 1080`, `fps: 24`, and `deviceScaleFactor: 1` (or integer `2` only if supersampling complex 3D/shaders).
  - Export lossless frames (PNG sequence) or `CRF 0` / Apple ProRes intermediate, or pass the x264 mastering flags directly to the renderer.
  - Ensure CSS/Canvas elements use integer pixel coordinates (`Math.round()`) to prevent sub-pixel font or border blurring.
- **Screen & Terminal Recordings (OBS / Screen Studio / QuickTime / VHS / asciinema):**
  - Resize the target monitor, virtual display, or browser viewport to **exactly `1920x1080` at 1x (100%) scaling** (or `1920x1080` HiDPI/Retina mode on macOS) before recording.
  - Increase font size and UI zoom *inside* the app (e.g., `150%–175%` browser zoom or `18pt–22pt` terminal font) inside a `1920x1080` canvas rather than recording a small region and scaling it up.
- **Design & 3D Tools (After Effects / Blender / DaVinci Resolve / Cavalry):**
  - Set project color space to **Rec.709 (sRGB)**, 8-bit output, `1920x1080`, `24.00 fps`. Avoid exporting unmapped 10-bit HDR/Log spaces directly to X.

---

## Before Encoding: Ask Whether to Keep the Sound

If the source has an audio track (check with `ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 <input>`), **ask the user whether the sound should be kept or removed before producing the final video**, and wait for the answer. Recordings sometimes include audio that should not be published. Do not decide on your own, and ask again for each new video.

- **Remove:** add `-an` to the ffmpeg command (and drop the `-c:a`/`-b:a`/`-ar` options), or pass `--no-audio` to the helper script.
- **Keep:** use the presets as written.
- If the source has no audio track, there is nothing to ask.

## Phase 2: Mastering & Encoding Rules (`FFmpeg`)

Once your source is authored natively (or if you must convert an existing file), run it through X's optimal H.264 mastering pipeline:

1. **Bypass Scaling When Already Native (`1920x1080`)**
   - If the source was built at `1920x1080` (or `1080x1080` / `1080x1920`), **do not run a scale filter**. Only apply `lanczos` scaling if converting an oversized legacy source.
2. **Target `H.264 High Profile, Level 5.0` (`avc1.640032`) & `yuv420p`**
   - Matches X's highest 1080p stream spec (`avc1.640032`) and avoids server-side color-space shifts.
3. **Lock Keyframe Intervals (GOP) to Exactly 2 Seconds**
   - Set `-g` and `-keyint_min` to `2 × fps` (`-g 48` for 24 fps, `-g 60` for 30 fps, `-g 120` for 60 fps) with `-sc_threshold 0` to align with X's HLS segmenter.
4. **Preserve Crisp Edges & Dark Gradients (`x264-params`)**
   - Use `-x264-params "ref=5:bframes=3:aq-mode=3:aq-strength=0.8:deblock=-1,-1"` to prevent H.264's in-loop deblocker from softening sharp UI/text (`deblock=-1,-1`) and protect dark backgrounds from banding (`aq-mode=3`).

---

## Standard FFmpeg Workflows

### Preset A: Native 1080p Master (No Scaling — Best When Built at 1920x1080 @ 24fps)
Use when your animation, render, or recording was already authored at exact target dimensions and frame rate.

```bash
ffmpeg -i native_1080p_24fps_source.mov \
  -c:v libx264 -profile:v high -level:v 5.0 -pix_fmt yuv420p \
  -preset veryslow -crf 16 -maxrate 12M -bufsize 24M \
  -x264-params "ref=5:bframes=3:aq-mode=3:aq-strength=0.8:deblock=-1,-1" \
  -g 48 -keyint_min 48 -sc_threshold 0 \
  -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart \
  output_x_native.mp4
```

### Preset B: Downscale & Conform Existing Video (24 fps — Maximum BPP Clarity)
Use when converting an existing 4K or non-standard video into X's `1920x1080 @ 24fps` sweet spot.

```bash
ffmpeg -i input.mp4 \
  -vf "scale='min(1920,iw)':-2:flags=lanczos,fps=24" \
  -c:v libx264 -profile:v high -level:v 5.0 -pix_fmt yuv420p \
  -preset veryslow -crf 16 -maxrate 12M -bufsize 24M \
  -x264-params "ref=5:bframes=3:aq-mode=3:aq-strength=0.8:deblock=-1,-1" \
  -g 48 -keyint_min 48 -sc_threshold 0 \
  -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart \
  output_x_24fps.mp4
```

### Preset C: High-Motion UI / Screen Recording (60 fps)
Use when smooth cursor/scroll motion is prioritized over per-frame texture density.

```bash
ffmpeg -i input.mp4 \
  -vf "scale='min(1920,iw)':-2:flags=lanczos,fps=60" \
  -c:v libx264 -profile:v high -level:v 5.0 -pix_fmt yuv420p \
  -preset veryslow -crf 17 -maxrate 15M -bufsize 30M \
  -x264-params "ref=4:bframes=3:aq-mode=3:aq-strength=0.8:deblock=-1,-1" \
  -g 120 -keyint_min 120 -sc_threshold 0 \
  -c:a aac -b:a 128k -ar 48000 \
  -movflags +faststart \
  output_x_60fps.mp4
```

---

## Helper Script

`scripts/encode_for_x.sh` (in this skill's folder) applies the mastering pass automatically:

```bash
bash scripts/encode_for_x.sh [--no-audio] <input_video> [fps: 24|30|60] [output.mp4]
```

- `--no-audio` drops the sound track (only after the user has said to remove it; see "Before Encoding" above).
- Skips the scaler when the source already fits X's frame (1920x1080 landscape, 1080x1080 square, 1080x1920 vertical) and the frame-rate filter when it already runs at the exact integer target rate.
- Otherwise fits the video inside that frame with `lanczos`, keeping the aspect ratio and even dimensions.
- Prints the `ffprobe` check from the next section when it finishes.

---

## Verification & Inspection Commands

1. **Verify local output file before uploading:**
   ```bash
   ffprobe -v error -select_streams v:0 \
     -show_entries stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,bit_rate \
     -of default=noprint_wrappers=1 output_x_native.mp4
   ```
   *Expected:* `codec_name=h264`, `profile=High`, `level=50`, `pix_fmt=yuv420p`, `r_frame_rate=24/1` (or `30/1`, `60/1`), and exact target dimensions (`1920x1080`, `1080x1080`, or `1080x1920`).

2. **Audit any live X post's video streams:**
   ```bash
   yt-dlp -F <tweet_url>
   ffprobe -v error -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,bit_rate -of default=noprint_wrappers=1 "$(yt-dlp -g -f bestvideo <tweet_url>)"
   ```

## Publishing Checklist for X

- **Upload via Desktop Web (`x.com`):** Never upload high-clarity masters from the iOS/Android mobile app, which applies an aggressive client-side pre-compression pass.
- **Keep Duration Under ~2 Minutes When Possible:** Videos under 60–120 seconds consistently receive X's top `http-10368` (`avc1.640032`) transcode tier.
