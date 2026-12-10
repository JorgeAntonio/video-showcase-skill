"""Check the environment and create a Remotion project from the template.

Usage:  python setup.py <dest> [--no-install]

<dest> is a NEW folder (it must not exist or must be empty). Keep its path short: on Windows a long
path stops Remotion from launching its render browser (260-character limit), so something like
<temp>/rm is better than a deep project folder.

Steps: check Node/npm and the Python packages -> copy assets/remotion-template into <dest>
-> `npm ci` (reproducible install from the lockfile). Nothing outside <dest> is touched.
"""
import argparse
import importlib.util
import pathlib
import re
import shutil
import subprocess
import sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "remotion-template"
NODE_OK = ((20, 19), (22, 13))  # Remotion supports ^20.19 || ^22.13 || >=24


def check_node():
    node, npm = shutil.which("node"), shutil.which("npm")
    if not node or not npm:
        sys.exit("Node.js and npm are required (https://nodejs.org). Install Node 22 LTS or newer and retry.")
    out = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = (int(x) for x in re.match(r"v(\d+)\.(\d+)", out).groups())
    ok = major >= 24 or any(major == m and minor >= n for m, n in NODE_OK)
    if not ok:
        sys.exit(f"Node {out} is too old for Remotion. Use Node 20.19+, 22.13+ or 24+.")
    print(f"node {out}  ok")
    return npm


def check_python_packages():
    missing = [m for m in ("playwright", "numpy", "imageio_ffmpeg") if importlib.util.find_spec(m) is None]
    if missing:
        print("missing Python packages:", ", ".join(missing))
        print("  install with:  pip install -r " + str(pathlib.Path(__file__).with_name("requirements.txt")))
    else:
        print("python packages  ok")
    return not missing


def main(a):
    npm = check_node()
    python_ok = check_python_packages()
    dest = pathlib.Path(a.dest).resolve()
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} already exists and is not empty. Choose a new folder.")
    if sys.platform == "win32" and len(str(dest)) > 60:
        print(f"warning: {dest} is a long path; Remotion's render browser may fail to start. Prefer a shorter one.")
    shutil.copytree(TEMPLATE, dest, ignore=shutil.ignore_patterns("node_modules", "out", "*.log"), dirs_exist_ok=True)
    print(f"template copied to {dest}")
    if not a.no_install:
        subprocess.run([npm, "ci", "--maxsockets=4", "--fetch-retries=8"], cwd=dest, check=True)
        print("dependencies installed")
    print("\nnext: put screenshots in", dest / "public" / "<folder>", "and edit", dest / "src" / "script.json")
    if not python_ok:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dest")
    ap.add_argument("--no-install", action="store_true", help="copy the template but skip npm ci")
    main(ap.parse_args())
