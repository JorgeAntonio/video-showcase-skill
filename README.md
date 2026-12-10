# video-showcase

Agent skill that turns a website or repository into a dynamic **showcase video**: Remotion motion graphics at 1080p, on-screen text, original synthesized music, no voiceover. Colors and style come from the project itself.

Skill para agentes que convierte una web o un repositorio en un **video showcase dinámico**: motion graphics en Remotion (1080p), textos en pantalla, música original y sin voz. Los colores y el estilo salen del propio proyecto. Las instrucciones de la skill están en español.

## Instalar

```bash
npx skills add JorgeAntonio/video-showcase-skill
```

También funciona copiando `skills/video-showcase` a `~/.claude/skills/` (Claude Code) o a la carpeta de skills de tu agente.

## Uso

Pídele a tu agente, por ejemplo:

> Haz un video showcase de 30 segundos de https://mi-proyecto.vercel.app

El agente prueba la web con Playwright, escribe un guion, arma las escenas con la plantilla de Remotion, genera la música, revisa los cuadros y entrega un `.mp4`. Al final informa qué probó, qué alteró para capturar y qué fallos encontró en el proyecto.

## Qué incluye

| Ruta | Contenido |
|---|---|
| `skills/video-showcase/SKILL.md` | Estilo, flujo de trabajo y reglas de entrega |
| `scripts/capturar.py` | Capturas de escritorio y móvil con Playwright, más un informe de la web |
| `scripts/musica.py` | Música original sincronizada con los cortes (NumPy), sin canciones de terceros |
| `scripts/revisar.py` | Hoja de contactos y datos técnicos del video (duración, pistas, volumen) |
| `assets/plantilla-remotion/` | Proyecto Remotion que se llena con un guion JSON |
| `references/` | Herramientas y versiones, cómo levantar un repositorio, problemas ya resueltos |

## Requisitos

Node.js, Python 3, Microsoft Edge o Chrome, y `pip install playwright numpy imageio-ffmpeg`. Versiones usadas en [herramientas.md](skills/video-showcase/references/herramientas.md). Hecha y probada en Windows 11; no se ha probado en macOS ni en Linux.

## Licencias

Esta skill es MIT. [Remotion](https://remotion.dev/license) tiene su propia licencia: es gratuita para personas y equipos pequeños, y las organizaciones más grandes necesitan una licencia de empresa.
