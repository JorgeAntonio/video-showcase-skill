# video-showcase

[![CI](https://github.com/JorgeAntonio/video-showcase-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/JorgeAntonio/video-showcase-skill/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/github/license/JorgeAntonio/video-showcase-skill)](LICENSE)
[![skills.sh](https://skills.sh/b/jorgeantonio/video-showcase-skill)](https://skills.sh/jorgeantonio/video-showcase-skill)

An [agent skill](https://agentskills.io) that turns a website or repository into a dynamic **showcase video**: Remotion motion graphics at 1080p, on-screen text and original synthesized music, with **no voiceover**. Colors and style come from the project itself, and every interface moves: 3D browser windows, a cursor that clicks, text that types itself, a transition at every cut.

<p align="center"><img src="docs/preview.jpg" alt="Contact sheet of a demo video made with the skill: intro, browser windows with zoom, product mosaic, phones and outro" width="820"></p>

The demo above was made from a fictional project (`tests/fixtures/demo-project`) with this very skill; the video is attached to each [release](https://github.com/JorgeAntonio/video-showcase-skill/releases).

## Install

```bash
npx skills add JorgeAntonio/video-showcase-skill
```

Other forms (see the [CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)):

```bash
# only this skill, for one agent, without prompts
npx skills add JorgeAntonio/video-showcase-skill --skill video-showcase -a claude-code -y

# for every project of your user instead of the current one
npx skills add JorgeAntonio/video-showcase-skill --skill video-showcase -a codex -g

# pin a release
npx skills add JorgeAntonio/video-showcase-skill@v1.0.0 --skill video-showcase
```

By hand: copy `skills/video-showcase` into your agent's skills folder (for Claude Code: `~/.claude/skills/` or `<project>/.claude/skills/`).

The CLI collects anonymous install telemetry; set `DISABLE_TELEMETRY=1` to turn it off. This skill is independent: you do not need [event-site-skill](https://github.com/JorgeAntonio/event-site-skill) (its companion for building event websites) to use it.

## Use

Ask your agent, for example:

> Make a 30-second showcase video of https://my-project.vercel.app

> Here are 8 hackathon projects (links below). Make a 20-second summary video, same time for each one, no winner.

> I need a video of this GitHub repo, but it has to be started locally first: https://github.com/me/my-app

The agent tests the site with Playwright, writes a script, builds the scenes with the Remotion template, generates the music, reviews the frames and delivers an `.mp4`. At the end it reports what it tested, what it altered to capture, and what defects it found in the project.

## What's inside

| Path | Contents |
|---|---|
| `skills/video-showcase/SKILL.md` | Style, workflow and delivery rules |
| `scripts/capture.py` | Desktop and mobile screenshots with Playwright, plus a report on the site |
| `scripts/music.py` | Original music synced to the cuts (NumPy), no third-party songs |
| `scripts/review.py` | Technical checks (duration, resolution, audio) and a contact sheet |
| `scripts/setup.py` | Checks the environment and creates the Remotion project from the template |
| `assets/remotion-template/` | Remotion project filled in from a JSON script (lockfile included) |
| `references/` | Requirements and licenses, how to run a repository, solved problems |
| `tests/` | Validation, a fictional demo project and an end-to-end smoke test |

## Requirements

- Node.js 20.19+, 22.13+ or 24+, and npm
- Python 3.9+ with `pip install -r skills/video-showcase/scripts/requirements.txt`
- Microsoft Edge, Chrome or Playwright's Chromium (`python -m playwright install chromium`)
- Internet access the first time (npm packages and Remotion's render browser, about 130 MB)

## Platform support

| Platform | Evidence |
|---|---|
| Windows 11 | Verified by hand: capture, music, template install, type check, still and full render with review checks |
| Ubuntu (GitHub Actions) | Verified in [CI](https://github.com/JorgeAntonio/video-showcase-skill/actions/workflows/ci.yml): smoke test with a full render |
| macOS (GitHub Actions) | Verified in CI: smoke test with a rendered frame |
| Windows (GitHub Actions) | Verified in CI: smoke test with a rendered frame |
| Arch Linux and other distributions | Not tested. Remotion's browser needs system libraries; see [troubleshooting](skills/video-showcase/references/troubleshooting.md) |

## Safety and privacy

- The scripts only read what you point them at and write only to the folders you pass. They never delete files.
- `capture.py` accepts `http(s)` URLs only and refuses private-network addresses unless you pass `--allow-private`; it never clicks, logs in or submits forms.
- The skill itself sends nothing anywhere and has no telemetry. Installing dependencies downloads packages from npm and PyPI and Remotion's browser from remotion.media.
- Third-party repositories are treated as untrusted: the skill reads them before running anything and installs with `--ignore-scripts`.
- Check consent before publishing a video of other people's work, especially when minors are involved.

## Licenses

This skill is [MIT](LICENSE). It builds on [Remotion](https://www.remotion.dev/docs/license), which has its own license: free for individuals, non-profits and companies with up to 3 employees; larger for-profit companies need a company license. Check the current terms before using it at work. Other dependencies (Playwright, NumPy, imageio-ffmpeg, React, TypeScript) use permissive licenses.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md).
