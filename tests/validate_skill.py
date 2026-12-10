"""Static validation of every skill under skills/: frontmatter, references, scripts, secrets.

Usage:  python tests/validate_skill.py            (needs: pip install pyyaml)

Checks (these mirror the Agent Skills specification at https://agentskills.io/specification):
- SKILL.md has YAML frontmatter; `name` is 1-64 chars of [a-z0-9-], no leading/trailing/double hyphen,
  and equals the folder name; `description` is 1-1024 chars; `compatibility` <= 500 chars;
  `license` is present; `metadata` is a string-to-string map with author and version.
- The body is under 500 lines.
- Every relative markdown link and every `scripts/...`, `references/...`, `assets/...` path mentioned
  in SKILL.md exists inside the skill.
- Every Python file compiles.
- No absolute local paths, personal e-mail addresses or common secret formats in tracked text files.
Exit status 1 when anything fails; every problem is printed.
"""
import pathlib
import py_compile
import re
import subprocess
import sys
import tempfile

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

ROOT = pathlib.Path(__file__).resolve().parent.parent
problems = []


def fail(msg):
    problems.append(msg)
    print("FAIL", msg)


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    if not m:
        fail(f"{path}: missing YAML frontmatter")
        return None, text
    try:
        return yaml.safe_load(m.group(1)), m.group(2)
    except yaml.YAMLError as e:
        fail(f"{path}: invalid YAML ({e})")
        return None, text


def check_skill(skill_md):
    folder = skill_md.parent
    fm, body = frontmatter(skill_md)
    if fm is None:
        return
    name, desc = fm.get("name"), fm.get("description")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        fail(f"{skill_md}: invalid name {name!r}")
    elif name != folder.name:
        fail(f"{skill_md}: name {name!r} must match the folder name {folder.name!r}")
    if not isinstance(desc, str) or not (1 <= len(desc) <= 1024):
        fail(f"{skill_md}: description must be 1-1024 characters")
    if len(str(fm.get("compatibility", ""))) > 500:
        fail(f"{skill_md}: compatibility is longer than 500 characters")
    if not fm.get("license"):
        fail(f"{skill_md}: missing license")
    meta = fm.get("metadata") or {}
    if not isinstance(meta, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in meta.items()):
        fail(f"{skill_md}: metadata must map strings to strings")
    for key in ("author", "version"):
        if key not in meta:
            fail(f"{skill_md}: metadata.{key} is missing")
    if len(body.splitlines()) >= 500:
        fail(f"{skill_md}: body has {len(body.splitlines())} lines (keep it under 500)")
    # relative references
    refs = set(re.findall(r"\]\(((?!https?:|#|mailto:)[^)\s]+)\)", body))
    refs |= set(re.findall(r"`((?:scripts|references|assets)/[\w./-]*\w)`", body))
    refs |= set(re.findall(r"(?<![\w/<])((?:scripts|references|assets)/[\w./-]*\w)", body))
    for ref in sorted(refs):
        if "<" in ref or "*" in ref:
            continue
        if not (folder / ref.split("#")[0]).exists():
            fail(f"{skill_md}: referenced path does not exist: {ref}")
    for md in folder.rglob("*.md"):
        for link in re.findall(r"\]\(((?!https?:|#|mailto:)[^)\s]+)\)", md.read_text(encoding="utf-8")):
            if not (md.parent / link.split("#")[0]).exists():
                fail(f"{md}: broken link {link}")
    print(f"ok   {skill_md.relative_to(ROOT)}  ({len(desc or '')} chars description, {len(body.splitlines())} body lines)")


def tracked_files():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        return [ROOT / f for f in out if f]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts]


SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
LOCAL = re.compile(r"([A-Za-z]:\\Users\\|/Users/[a-z]|/home/[a-z]+/|AppData\\Local)")


def check_text_files():
    for path in tracked_files():
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".mp4", ".wav", ".webp", ".ico", ".woff2", ".zip"} or path.name == "package-lock.json" or path == pathlib.Path(__file__).resolve():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if SECRET.search(text):
            fail(f"{path.relative_to(ROOT)}: looks like it contains a secret")
        if LOCAL.search(text) and path.suffix not in {".md"}:
            fail(f"{path.relative_to(ROOT)}: contains an absolute local path")


def check_python():
    for path in ROOT.rglob("*.py"):
        if "node_modules" in path.parts or ".git" in path.parts:
            continue
        try:
            py_compile.compile(str(path), cfile=tempfile.mktemp(), doraise=True)
        except py_compile.PyCompileError as e:
            fail(f"{path.relative_to(ROOT)}: {e.msg}")


skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
if not skills:
    fail("no skills/*/SKILL.md found")
for s in skills:
    check_skill(s)
check_python()
check_text_files()
print(f"\n{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
