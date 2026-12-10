"""End-to-end smoke test of the skill with a fictional demo project (no external network needed
except for installing dependencies).

Usage:  python tests/smoke_test.py [--full] [--keep] [--browser chromium|chrome|msedge] [--out PATH]

Steps: serve tests/fixtures/demo-project locally -> capture.py -> music.py -> setup.py (npm ci)
-> tsc -> render one still (default) or the whole video (--full) -> review.py checks.
Everything happens in a temporary folder that is deleted at the end (unless --keep).
With --full and --out the rendered video is copied to PATH.
"""
import argparse
import functools
import http.server
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "video-showcase"
SCRIPTS = SKILL / "scripts"
FIXTURE = ROOT / "tests" / "fixtures" / "demo-project"
NPM = shutil.which("npm")
NPX = shutil.which("npx")


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # keep the test output readable
            pass

    handler = functools.partial(Quiet, directory=str(FIXTURE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main(a):
    if not NPM or not NPX:
        sys.exit("npm/npx not found")
    work = pathlib.Path(tempfile.mkdtemp(prefix="vs"))
    server = serve()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        shots = work / "shots"
        cmd = [sys.executable, SCRIPTS / "capture.py", url, shots, "--wait", "1500"]
        if a.browser:
            cmd += ["--browser", a.browser]
        run(cmd)
        info = json.loads((shots / "info.json").read_text(encoding="utf-8"))
        assert info["status"] == 200 and not info["errors"], f"demo page reported problems: {info['errors']}"
        assert info["mobile_width"] <= 390, "demo page overflows horizontally on mobile"

        project = work / "rm"
        run([sys.executable, SCRIPTS / "setup.py", project])
        script = json.loads((project / "src" / "script.json").read_text(encoding="utf-8"))
        script["folder"] = "demo"
        script["brand"].update(name="Aroma Café", url="aroma-cafe.example", bg="#c2410c", bg2="#7c2d12", accent="#fed7aa", accent2="#fff7ed", accentInk="#3b1d0f")
        script["intro"].update(title="Aroma Café", label="DEMO PROJECT", text="Coffee worth the walk")
        script["outro"].update(title="Aroma Café", text="Visit us")
        (project / "script.test.json").write_text(json.dumps(script), encoding="utf-8")
        public = project / "public" / "demo"
        public.mkdir(parents=True)
        for f in shots.glob("*.png"):
            shutil.copy(f, public / f.name)
        run([sys.executable, SCRIPTS / "music.py", project / "script.test.json", public / "music.wav", "--style", "soft"])

        run([NPX, "tsc"], cwd=project)
        if a.full:
            video = work / "demo.mp4"
            run([NPX, "remotion", "render", "Showcase", video, "--props=script.test.json", "--crf=23"], cwd=project)
            frames = script["intro"]["duration"] + sum(s["duration"] for s in script["scenes"]) + script["outro"]["duration"]
            run([sys.executable, SCRIPTS / "review.py", video, work / "sheet.jpg", "--duration", frames / script["fps"], "--size", "1920x1080", "--require-audio"])
            if a.out:
                shutil.copy(video, a.out)
                shutil.copy(work / "sheet.jpg", pathlib.Path(a.out).with_suffix(".sheet.jpg"))
        else:
            still = work / "still.jpg"
            run([NPX, "remotion", "still", "Showcase", still, "--frame=120", "--props=script.test.json"], cwd=project)
            assert still.stat().st_size > 20_000, "the rendered still looks empty"
        print("SMOKE TEST PASSED")
    finally:
        server.shutdown()
        if a.keep:
            print("kept:", work)
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--full", action="store_true", help="render the whole video instead of one frame")
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder")
    ap.add_argument("--browser", choices=["chromium", "chrome", "msedge"])
    ap.add_argument("--out", help="with --full: copy the video here")
    main(ap.parse_args())
