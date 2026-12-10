"""Original music synthesized with numpy, synced to the cuts of the script.

Usage:  python music.py <script.json> <out.wav> [--style energetic|chiptune|soft] [--seed N]

Uses no third-party songs or samples, so the video can be published without
licensing issues. Every cut between scenes gets a sweep and the outro gets a chord.
The script is the same JSON the Remotion template renders (intro, scenes, outro durations in frames).
"""
import argparse
import json
import os
import sys
import wave

try:
    import numpy as np
except ImportError:
    sys.exit("NumPy is not installed. Run: pip install -r requirements.txt  (in the skill's scripts/ folder)")

SR = 44100
STYLES = {
    # bpm, waveform, kick level, clap level, hi-hat level
    "energetic": dict(bpm=118, wave="pluck", kick=0.60, clap=0.18, hat=0.11),
    "chiptune": dict(bpm=120, wave="square", kick=0.48, clap=0.15, hat=0.06),
    "soft": dict(bpm=92, wave="pluck", kick=0.28, clap=0.0, hat=0.05),
}
# A minor - F - C - G: (bass note, chord notes) as MIDI numbers
CHORDS = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [60, 64, 67, 72]), (43, [59, 62, 67, 71])]
ARPEGGIO = [(0, 3), (0.75, 2), (1.5, 3), (2, 1), (2.5, 2), (3.25, 0)]


def compose(script, style, seed):
    e = STYLES[style]
    fps = script.get("fps", 30)
    durations = [script["intro"]["duration"]] + [s["duration"] for s in script["scenes"]] + [script["outro"]["duration"]]
    total = sum(durations) / fps
    cuts = [float(c) for c in np.cumsum(durations)[:-1] / fps]
    beat = 60 / e["bpm"]
    bar = beat * 4
    n = int(SR * total)
    mix = np.zeros((n, 2))
    rng = np.random.default_rng(seed)

    def t(d):
        return np.arange(int(SR * d)) / SR

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def put(t0, sig, g=1.0, pan=0.0):
        i = int(max(t0, 0) * SR)
        if i >= n:
            return
        s = sig[: n - i] * g
        mix[i : i + len(s), 0] += s * np.sqrt((1 - pan) / 2)
        mix[i : i + len(s), 1] += s * np.sqrt((1 + pan) / 2)

    def note(m, d=0.35, decay=12.0):
        x, f = t(d), hz(m)
        if e["wave"] == "square":
            s = np.where((x * f) % 1 < 0.25, 0.55, -0.55) * np.exp(-decay * 0.3 * x)
        else:
            s = (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x) * np.exp(-8 * x)
                 + 0.2 * np.sin(6 * np.pi * f * x) * np.exp(-15 * x)) * np.exp(-decay * x)
        return s * np.minimum(1, x / 0.004) * np.minimum(1, (d - x) / 0.02)

    x = t(0.3)
    kick = np.sin(2 * np.pi * (50 * x + (110 / 32) * (1 - np.exp(-32 * x)))) * np.exp(-12 * x)
    x = t(0.05)
    hat = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-80 * x)
    x = t(0.2)
    clap = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-22 * x)

    # the beat starts after the intro and drops out for the outro
    start, end = cuts[0], cuts[-1]
    for b in range(int(np.ceil(total / bar))):
        bass, notes = CHORDS[b % 4]
        t0 = b * bar
        x = t(bar)
        env = np.minimum(1, x / 0.08) * np.minimum(1, (bar - x) / 0.08)
        for j, m in enumerate(notes[:3]):
            put(t0, np.sin(2 * np.pi * hz(m) * x) * env, 0.04, (j - 1) * 0.5)
        if t0 < end:
            for step, idx in ARPEGGIO:
                put(t0 + step * beat, note(notes[idx] + 12), 0.14, 0.1)
                put(t0 + (step + 0.375) * beat, note(notes[idx] + 12, 0.2, 18), 0.04, -0.6)
        for k in range(8):
            tk = t0 + k * beat / 2
            if not (start - 0.01 <= tk < end):
                continue
            x = t(beat / 2)
            f = hz(bass - 12 + (12 if k % 2 else 0))
            put(tk, (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x)) * np.exp(-7 * x) * np.minimum(1, x / 0.005), 0.23)
            if k % 2 == 0:
                put(tk, kick, e["kick"])
                if k % 4 == 2:
                    put(tk, clap, e["clap"])
            else:
                put(tk, hat, e["hat"], 0.35)

    for c in cuts:
        x = t(0.34)
        noise = np.convolve(rng.standard_normal(len(x)), np.ones(7) / 7, "same")
        put(c - 0.24, noise * np.sin(np.pi * x / 0.34) ** 3, 0.34)

    put(end, kick, 0.7)
    for j, m in enumerate([69, 72, 76, 81, 84]):
        put(end + j * 0.06, note(m, 1.7, 2.6), 0.16, (j - 2) / 4)

    fade_in, fade_out = int(SR * 0.08), int(SR * 0.6)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    mix = np.tanh(mix * 1.15)
    mix *= 0.82 / np.abs(mix).max()
    return mix, total


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--style", choices=STYLES, default="energetic")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    try:
        with open(a.script, encoding="utf-8") as fh:
            script = json.load(fh)
        durations = [script["intro"]["duration"], script["outro"]["duration"], *[s["duration"] for s in script["scenes"]]]
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"{a.script} is not a valid script (needs intro.duration, scenes[].duration, outro.duration): {e}")
    if not all(isinstance(d, (int, float)) and d > 0 for d in durations):
        sys.exit("Every duration in the script must be a positive number of frames.")
    mix, total = compose(script, a.style, a.seed)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print(f"ok: {a.out} ({total:.2f} s, style {a.style})")
