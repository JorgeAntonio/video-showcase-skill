# Security policy

This skill is installed and run by AI agents on other people's machines, so its scripts are written to be conservative: they write only where they are told, never delete files, accept only `http(s)` URLs and refuse private-network addresses by default.

## Reporting a vulnerability

Please do **not** open a public issue for a security problem. Use GitHub's private reporting: **Security → Report a vulnerability** on this repository. Include what you found, how to reproduce it and the version (`metadata.version` in `skills/video-showcase/SKILL.md`). You can expect an answer within a few days.

## Scope

In scope: the scripts in `skills/video-showcase/scripts/`, the Remotion template, the workflows in `.github/`, and instructions in `SKILL.md` that could make an agent do something unsafe.

Out of scope: vulnerabilities in Remotion, Playwright, npm or PyPI packages (report them upstream); the content of third-party sites or repositories someone films with the skill.

Dependencies are audited in CI (`pip-audit`, `npm audit`).
