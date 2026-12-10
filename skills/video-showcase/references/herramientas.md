# Herramientas usadas

Versiones con las que se hicieron los videos (Windows 11, 2026-11).

| Herramienta | Versión | Para qué |
|---|---|---|
| Claude Code (app de escritorio) | modelo de la sesión | Analizar y probar las webs, escribir scripts y composiciones, renderizar y revisar |
| [Remotion](https://remotion.dev) (`remotion`, `@remotion/cli`) | 4.0.547 | Video programado con React: escenas, animación y render a MP4 |
| `@remotion/media` | 4.0.547 | Pista de audio |
| `@remotion/google-fonts` | 4.0.547 | Tipografías de cada marca |
| React | 19.3.1 | Composiciones |
| TypeScript | 5.9.3 | Código y verificación de tipos |
| Skills de Remotion (`npx -y skills@latest add remotion-dev/skills -g -y`) | 4.0.547 | Buenas prácticas de Remotion para el asistente |
| Node.js / npm | 24.22.1 / 12.0.2 | Ejecutar Remotion y levantar proyectos |
| Python | 3.14.4 | Scripts de captura, música y revisión |
| Playwright para Python | 1.65.2 | Capturas e interacción con las webs, usando Microsoft Edge instalado (`channel="msedge"`) |
| NumPy | 2.5.5 | Música original sintetizada |
| imageio-ffmpeg | 0.8.2 | ffmpeg incluido: hojas de contacto, duración, pistas y volumen |
| Git | instalado en el sistema | Clonar los repositorios |
| Astro, Vite, Django, `python -m http.server` | las de cada repositorio | Levantar proyectos en local, según su tipo |

## Instalación en otra máquina

```powershell
pip install playwright==1.65.2 numpy imageio-ffmpeg
```

```powershell
npx -y skills@latest add remotion-dev/skills -g -y
```

Con `channel="msedge"` no hace falta descargar navegadores de Playwright. Sin Edge, usa `--navegador chrome`. La primera vez, Remotion descarga su propio navegador de render, así que necesita internet.

## Licencia de Remotion

Es gratuita para personas y equipos de hasta 3 integrantes; las organizaciones más grandes necesitan licencia de empresa. Revisa las condiciones vigentes en https://remotion.dev/license antes de un uso institucional.
