# Contributing

Thanks for helping. This repository is a single [agent skill](https://agentskills.io/specification); keep changes small and focused.

## Setup

```bash
pip install -r skills/video-showcase/scripts/requirements.txt pyyaml skills-ref
python -m playwright install chromium
```

## Before opening a pull request

```bash
python tests/validate_skill.py                 # frontmatter, references, scripts, secrets
agentskills validate skills/video-showcase     # reference validator of the Agent Skills spec
python tests/smoke_test.py                     # end to end: capture, music, type check, one rendered frame
```

`smoke_test.py --full` renders the whole demo video and runs the review checks. Set `DISABLE_TELEMETRY=1` when you run the skills CLI so tests do not count as installs.

## Guidelines

- Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `chore:`).
- Keep `SKILL.md` short (under 500 lines) and move detail to `references/`.
- Do not claim a platform is supported without evidence (a CI run or a recorded manual test).
- Never add secrets, personal data, third-party music or large media files. Demo content must be fictional.
- Update `CHANGELOG.md` for user-visible changes.
