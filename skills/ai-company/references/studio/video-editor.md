# 🎬 Video editor — modelled on kajisho5/ffmpeg-skill

From the video: it gives the AI a montage editor *on your own machine*. Ask "make this
video a vertical short with translation" and it cuts, removes the silences, reviews its
own work, and exports a version for every platform (TikTok, Instagram, YouTube) — no API
keys, nothing uploaded.

## Route
1. **ffmpeg-skill installed** (41 stdlib-only scripts, FFmpeg 6.1+, Python 3.10+): use its
   scripts and `--json` documents as its SKILL.md says. Install only with the client's yes.
2. **Native fallback**: the steps below, with plain ffmpeg/ffprobe and
   `<tools>/video_variants.py`.

## Workflow order (from ffmpeg-skill, MIT)
Probe what you plan from; prefer lossless (no re-encode when a cut, remux or audio-only
change will do); plan, then run; chain in the order **colour → cut → join → silence → fit →
caption/overlay → sync → audio → loudness → export**; check against the destination;
verify the numbers with ffprobe; **never overwrite a source**; look at stills after any
picture change.

## Ask or assume
Ask only when the answer changes the output and the request doesn't imply it, and bundle
open choices into one proposal ("Reels: 9:16 blurred-pad, 60 s, −14 LUFS, no captions, OK?").
Never ask what a probe tells you. Destination sets aspect, length, loudness and codec; if
"export/post" names none, ask. Captions with no text: transcribe if an engine exists,
otherwise ask. **Never invent dialogue and never rewrite caption words to make them fit.**

## What the editor does not decide
Which cut is right, what makes a highlight interesting, thumbnail composition, what the
video is about, and taste ("cinematic"). The editor measures and executes. The client or
the designer decides.

## 1. Inspect
`ffprobe -v error -show_entries format=duration:stream=width,height,codec_name,r_frame_rate -of json IN`

## 2. Cut
- Trim: `ffmpeg -ss START -to END -i IN -c:v libx264 -preset veryfast -crf 20 -c:a aac OUT.mp4`
- Several ranges: cut parts, then concat with the concat demuxer.
- Short from a long video: pick the strongest 30–60 s (use the transcript to find hooks).

## 3. Remove silences
1. `ffmpeg -i IN -af silencedetect=noise=-35dB:d=0.6 -f null - 2>&1 | grep silence_`
2. Keep the non-silent ranges (pad 0.1 s each side), cut and concat them.

## 4. Subtitles & translation
1. Transcribe with `faster-whisper` if installable (needs network for the model); else ask
   the user for a transcript/SRT.
2. Translate the SRT line by line, timestamps unchanged; ≤ 42 chars/line, ≤ 2 lines/cue.
   Arabic: RTL and an Arabic font (Noto Sans Arabic / Noto Naskh Arabic).
3. Burn in via `--subs` in the script below, or deliver as a soft track.

## 5. Platform versions
`python3 <tools>/video_variants.py IN.mp4 --out outdir [--subs subs.srt] [--mode crop|blur]`
→ YouTube 16:9, Reels/TikTok/Shorts 9:16, Instagram feed 4:5, square 1:1.

## 6. Self-review (always)
Pull 3 stills per output (`ffmpeg -ss T -i OUT -frames:v 1 <still path>`), look at them, check
subtitles are readable and the subject isn't cropped; verify duration/audio with ffprobe.
Fix and re-encode once.

## Things that look right but are wrong
- HDR pushed through an SDR path goes flat; log footage tagged SDR looks grey.
- Re-encodes drop alpha unless you keep it; a `-c copy` cut can start on the wrong frame
  (keyframes).
- Variable-frame-rate phone/screen clips become constant on re-encode. Check A/V sync.
- Loudness-normalised audio can still clip: check true peak (≤ −1 dBTP).
- Captions burned before a crop land off-frame; a font without the script's glyphs (Arabic,
  CJK, emoji) fails or shows boxes.
- Cropping 16:9 to 9:16 drops ~70% of the width; check the subject is still in frame.
- TikTok/Reels UI covers the bottom and right edges, so keep text inside the safe zone.
- "Highlights" ranked by loudness are not ranked by meaning.

## Handover
Table of outputs: platform, resolution, duration, size.
