"""Review a rendered video: technical checks and a contact sheet.

Usage:  python review.py <video.mp4> <sheet.jpg> [--every 1.5] [--columns 4]
                         [--duration SECONDS] [--size 1920x1080] [--require-audio]

Prints duration, resolution, streams and volume. With --duration, --size or --require-audio it also
checks them and exits with status 1 if any check fails, so it can gate a delivery or a CI job.
Uses the ffmpeg bundled with imageio-ffmpeg (no separate ffmpeg install needed).
Open the contact sheet and look at it: that is where cut-off text, overlapping elements, empty
screenshots and frozen scenes show up.
"""
import argparse
import math
import os
import re
import subprocess
import sys

try:
    import imageio_ffmpeg
except ImportError:
    sys.exit("imageio-ffmpeg is not installed. Run: pip install -r requirements.txt  (in the skill's scripts/ folder)")

FF = imageio_ffmpeg.get_ffmpeg_exe()


def run(*args):
    return subprocess.run([FF, "-hide_banner", *args], capture_output=True, text=True, errors="replace").stderr


def main(a):
    if not os.path.isfile(a.video):
        sys.exit(f"video not found: {a.video}")
    data = run("-i", a.video, "-af", "volumedetect", "-f", "null", "-")
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", data)
    if not dur:
        sys.exit("could not read the video:\n" + data[-1500:])
    h, m, s = dur.groups()
    total = int(h) * 3600 + int(m) * 60 + float(s)
    streams = [l.strip() for l in data.splitlines() if re.search(r"Stream #0:\d.*(Video|Audio):", l)]
    video = next((l for l in streams if "Video:" in l), "")
    size = re.search(r"\b(\d{3,5})x(\d{3,5})\b", video)
    resolution = f"{size.group(1)}x{size.group(2)}" if size else "unknown"
    has_audio = any("Audio:" in l for l in streams)
    volume = dict(re.findall(r"(mean_volume|max_volume): (-?[\d.]+) dB", data))
    print(f"duration: {total:.2f} s")
    print(f"resolution: {resolution}")
    for st in streams[:2]:
        print(st)
    print("volume:", volume or "NO AUDIO")

    problems = []
    if a.duration is not None and abs(total - a.duration) > 0.15:
        problems.append(f"duration {total:.2f}s differs from the expected {a.duration}s")
    if a.size and resolution != a.size:
        problems.append(f"resolution {resolution} differs from the expected {a.size}")
    if a.require_audio and (not has_audio or not volume or float(volume.get("max_volume", "-91")) < -60):
        problems.append("the video has no audible audio track")

    if a.sheet:
        frames = max(1, math.ceil((total - a.every / 2) / a.every))
        rows = math.ceil(frames / a.columns)
        vf = f"fps=1/{a.every},scale=480:-2,tile={a.columns}x{rows}:padding=6:color=white"
        os.makedirs(os.path.dirname(os.path.abspath(a.sheet)), exist_ok=True)
        out = run("-y", "-ss", str(a.every / 2), "-i", a.video, "-vf", vf, "-frames:v", "1", "-q:v", "3", a.sheet)
        if "Error" in out:
            print(out[-800:])
        print(f"contact sheet: {a.sheet} ({frames} frames, one every {a.every} s)")

    for p in problems:
        print("CHECK FAILED:", p)
    if problems:
        sys.exit(1)
    if a.duration is not None or a.size or a.require_audio:
        print("all checks passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("sheet", nargs="?", help="where to write the contact sheet (jpg); omit to skip it")
    ap.add_argument("--every", type=float, default=1.5)
    ap.add_argument("--columns", type=int, default=4)
    ap.add_argument("--duration", type=float, help="expected duration in seconds (tolerance 0.15)")
    ap.add_argument("--size", help="expected resolution, for example 1920x1080")
    ap.add_argument("--require-audio", action="store_true", help="fail if there is no audible audio")
    main(ap.parse_args())
