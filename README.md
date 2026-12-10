# video-showcase

An agent skill that turns a website or repository into a dynamic **showcase video**: Remotion motion graphics at 1080p, on-screen text and original synthesized music, with no voiceover. Colors and style come from the project itself.

## Install

```bash
npx skills add JorgeAntonio/video-showcase-skill
```

You can also copy `skills/video-showcase` into `~/.claude/skills/` (Claude Code) or your agent's skills folder.

## Use

Ask your agent, for example:

> Make a 30-second showcase video of https://my-project.vercel.app

The agent tests the site with Playwright, writes a script, builds the scenes with the Remotion template, generates the music, reviews the frames and delivers an `.mp4`. At the end it reports what it tested, what it altered to capture, and what defects it found in the project.

## What's inside

| Path | Contents |
|---|---|
| `skills/video-showcase/SKILL.md` | Style, workflow and delivery rules |
| `scripts/capture.py` | Desktop and mobile screenshots with Playwright, plus a report on the site |
| `scripts/music.py` | Original music synced to the cuts (NumPy), no third-party songs |
| `scripts/review.py` | Contact sheet and technical data of the video (duration, streams, volume) |
| `assets/remotion-template/` | Remotion project filled in from a JSON script |
| `references/` | Tools and versions, how to run a repository, solved problems |

## Requirements

Node.js, Python 3, Microsoft Edge or Chrome, and `pip install playwright numpy imageio-ffmpeg`. Versions used are in [tools.md](skills/video-showcase/references/tools.md). Built and tested on Windows 11; not tested on macOS or Linux.

## Licenses

This skill is MIT. [Remotion](https://remotion.dev/license) has its own license: it is free for individuals and small teams, and larger organizations need a company license.
