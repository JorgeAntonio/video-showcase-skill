# Tools used

Versions the videos were made with (Windows 11, 2026-11).

| Tool | Version | What for |
|---|---|---|
| Claude Code (desktop app) | session model | Analyze and test the sites, write scripts and compositions, render and review |
| [Remotion](https://remotion.dev) (`remotion`, `@remotion/cli`) | 4.0.547 | Programmatic video with React: scenes, animation and MP4 render |
| `@remotion/media` | 4.0.547 | Audio track |
| `@remotion/google-fonts` | 4.0.547 | Brand typefaces |
| React | 19.3.1 | Compositions |
| TypeScript | 5.9.3 | Code and type checking |
| Remotion skills (`npx -y skills@latest add remotion-dev/skills -g -y`) | 4.0.547 | Remotion best practices for the agent |
| Node.js / npm | 24.22.1 / 12.0.2 | Run Remotion and start projects |
| Python | 3.14.4 | Capture, music and review scripts |
| Playwright for Python | 1.65.2 | Screenshots and interaction with the sites, using the installed Microsoft Edge (`channel="msedge"`) |
| NumPy | 2.5.5 | Original synthesized music |
| imageio-ffmpeg | 0.8.2 | Bundled ffmpeg: contact sheets, duration, streams and volume |
| Git | system install | Clone repositories |
| Astro, Vite, Django, `python -m http.server` | whatever each repository uses | Run projects locally, depending on type |

## Install on another machine

```powershell
pip install playwright numpy imageio-ffmpeg
```

```powershell
npx -y skills@latest add remotion-dev/skills -g -y
```

With `channel="msedge"` there is no need to download Playwright browsers. Without Edge, use `--browser chrome`. The first time, Remotion downloads its own render browser, so it needs internet access.

## Remotion license

It is free for individuals and teams of up to 3 people; larger organizations need a company license. Check the current terms at https://remotion.dev/license before institutional use.
