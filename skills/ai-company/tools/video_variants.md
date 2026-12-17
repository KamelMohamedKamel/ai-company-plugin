# Tool: video_variants.py

Exports per-platform video variants with ffmpeg for the studio's video editor. Shipped as Markdown; extract it with the snippet in `SKILL.md` § Tools, then run the extracted `video_variants.py`.

### `video_variants.py`
~~~~python
"""Export platform-ready versions of one video with ffmpeg.

Usage:
  python3 video_variants.py INPUT.mp4 --out outdir [--subs subs.srt] [--mode crop|blur]
          [--only youtube,reels,feed,square] [--crf 21]
"""
import argparse
import os
import subprocess
import sys

PRESETS = {
    "youtube": (1920, 1080),  # 16:9
    "reels": (1080, 1920),    # 9:16 Reels / TikTok / Shorts
    "feed": (1080, 1350),     # 4:5 Instagram feed
    "square": (1080, 1080),   # 1:1
}


def build_filter(w, h, mode, subs):
    if mode == "crop":
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
              f"crop={w}:{h},setsar=1")
        chain = f"[0:v]{vf}[v]"
    else:  # blurred background, full frame on top
        chain = (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"scale=iw/4:ih/4,boxblur=10:2,scale={w}:{h}[bg];"
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]"
        )
    if subs:
        path = subs.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        chain = chain[:-3] + f"[pre];[pre]subtitles='{path}'[v]"
    return chain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="variants")
    ap.add_argument("--subs")
    ap.add_argument("--mode", choices=["crop", "blur"], default="blur")
    ap.add_argument("--only", help="comma list of: " + ",".join(PRESETS))
    ap.add_argument("--crf", type=int, default=21)
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    names = a.only.split(",") if a.only else list(PRESETS)
    base = os.path.splitext(os.path.basename(a.input))[0]
    for name in names:
        if name not in PRESETS:
            sys.exit(f"unknown preset: {name}")
        w, h = PRESETS[name]
        out = os.path.join(a.out, f"{base}_{name}_{w}x{h}.mp4")
        cmd = [
            "ffmpeg", "-y", "-i", a.input,
            "-filter_complex", build_filter(w, h, a.mode, a.subs),
            "-map", "[v]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", out,
        ]
        print("→", out, flush=True)
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("done")


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
~~~~
