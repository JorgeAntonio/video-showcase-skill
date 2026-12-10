"""Review a rendered video: contact sheet and technical data.

Usage:  python -P review.py <video.mp4> <sheet.jpg> [--every 1.5] [--columns 4]

Uses the ffmpeg bundled with imageio-ffmpeg (no separate ffmpeg install needed).
Prints duration, streams and volume. Open the contact sheet and look at it: that is
where cut-off text, overlapping elements, empty screenshots and frozen scenes show up.
"""
import argparse
import math
import re
import subprocess

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def run(*args):
    return subprocess.run([FF, "-hide_banner", *args], capture_output=True, text=True, errors="replace").stderr


def main(a):
    data = run("-i", a.video, "-af", "volumedetect", "-f", "null", "-")
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", data)
    if not dur:
        raise SystemExit("could not read the video:\n" + data[-1500:])
    h, m, s = dur.groups()
    total = int(h) * 3600 + int(m) * 60 + float(s)
    streams = [l.strip() for l in data.splitlines() if re.search(r"Stream #0:\d.*(Video|Audio):", l)]
    volume = re.findall(r"(mean_volume|max_volume): (-?[\d.]+) dB", data)
    print(f"duration: {total:.2f} s")
    for st in streams[:2]:
        print(st)
    print("volume:", dict(volume) or "NO AUDIO")

    frames = max(1, math.ceil((total - a.every / 2) / a.every))
    rows = math.ceil(frames / a.columns)
    vf = f"fps=1/{a.every},scale=480:-2,tile={a.columns}x{rows}:padding=6:color=white"
    out = run("-y", "-ss", str(a.every / 2), "-i", a.video, "-vf", vf, "-frames:v", "1", "-q:v", "3", a.sheet)
    if "Error" in out:
        print(out[-800:])
    print(f"contact sheet: {a.sheet} ({frames} frames, one every {a.every} s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("sheet")
    ap.add_argument("--every", type=float, default=1.5)
    ap.add_argument("--columns", type=int, default=4)
    main(ap.parse_args())
