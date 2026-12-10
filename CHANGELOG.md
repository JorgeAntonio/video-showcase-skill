# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-10

First stable release, prepared for [skills.sh](https://skills.sh).

### Added
- `license`, `compatibility` and `metadata` (author, version) in the `SKILL.md` frontmatter.
- `scripts/setup.py`: checks Node and the Python packages and creates the Remotion project from the template with a reproducible `npm ci`.
- `scripts/review.py` checks: `--duration`, `--size` and `--require-audio` exit with an error when the video does not match.
- `scripts/requirements.txt` for the Python dependencies.
- Tests: `tests/validate_skill.py` (spec, references, scripts, secrets), a fictional demo project and an end-to-end smoke test.
- GitHub Actions CI on Ubuntu, macOS and Windows, with the skills CLI telemetry disabled.
- README, SECURITY and CONTRIBUTING documents, and a changelog.

### Changed
- Commands are shell-neutral (no PowerShell-only syntax); `python` instead of `python -P`.
- `capture.py` falls back from Edge to Chrome to Playwright's Chromium, accepts only `http(s)` URLs and refuses private-network addresses unless `--allow-private` is given.
- Remotion packages updated from 4.0.547 to 4.0.549 to remove a high-severity advisory in `ws`; the template lockfile has no known vulnerabilities.
- The template `package.json` no longer carries unused lint tooling, and all Remotion packages are pinned to the same exact version.

### Fixed
- Windows long-path failure of Remotion's render browser is detected and documented.

[1.0.0]: https://github.com/JorgeAntonio/video-showcase-skill/releases/tag/v1.0.0
