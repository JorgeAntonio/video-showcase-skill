---
name: video-showcase
description: Creates dynamic showcase videos (Remotion motion graphics, 1080p, with on-screen text and original music, no voiceover) of a website, app or repository, using real screenshots and each project's own colors and style. Use whenever someone asks for a video of a project, an elevator pitch, demo, trailer, showcase, reel or a summary video of one or several projects (for example from a hackathon), even if they only paste a URL or a GitHub link and say "now I want a video of this one", and even if the project first has to be started locally.
---

# Project showcase video

Turns a website or repository into a short video that **shows the product in motion**. Useful for presenting hackathon projects, a portfolio or your own product.

## Agreed style

A video with a voiceover and static screens with captions feels like a PowerPoint with sound. So the style is this:

- **No voiceover.** Short on-screen texts explain everything.
- **With sound:** original music synced to the cuts.
- **Every interface moves:** 3D windows, zoom into the feature being explained, a cursor that clicks, text that types itself, results that appear, a transition at every cut. No shot stays still for more than 2 seconds.
- **Each project gets its own identity:** colors, typography, background motif, transition and music come from the project's site. Two videos must not look like the same template recolored.
- **One final video** per request, unless variants are asked for.
- Format: 1920x1080, 30 fps, H.264 + AAC. Whatever length is requested; if none is given, 30 to 50 s.
- If asked to shorten it "without cutting content", speed up the pace and keep all the scenes.

## Before starting

Only clarify what changes the result and cannot be inferred: which project and how long. If they say "the others", count the ones that do not have a video yet, and explain that interpretation when delivering.

Tools and versions: [references/tools.md](references/tools.md). If Remotion skills are installed, load `remotion-best-practices` before writing code.

## Workflow

Work in the session's temp folder. Only the result goes to the user's folder: `video-<slug>/<slug>-showcase.mp4`.

### 1. Get to know and test the project

If it has to be started from a repository, follow [references/running-projects.md](references/running-projects.md).

```powershell
python -P <skill>/scripts/capture.py <url> <work>/shots
```

Read `info.json` (sections, buttons, colors, fonts, errors) and **look at the images**. Then write your own Playwright script that walks through the main features the way a person would (filters, search, chat or AI, cart, game) and capture each state: before, during and after.

- Wait for the real response (`page.expect_response` or a DOM change) before capturing. A fixed pause often captures the loading indicator.
- Do not create accounts, send messages or orders, or make payments. If a flow ends in WhatsApp or email, capture the generated link and stop there.
- Use clearly fictional data in forms ("Example customer").
- Note what worked, what failed and what could not be tested. You need it for the delivery.

### 2. Script

Plan 5 to 9 scenes. Structure that worked:

| Scene | Content |
|---|---|
| Intro | Name and promise in one sentence |
| Cover | The first screen, with the idea of the project |
| 2 to 5 features | One per scene, with the interaction animated. The strongest one (AI, game, cart) gets more time |
| Mosaic | Wall of products, cards or content, to show breadth |
| Mobile | 2 or 3 phones, only if it looks good on mobile |
| Outro | Name, tagline and URL |

Pacing guidelines: titles of 3 to 6 words, one idea per scene, scenes of 2.5 to 5 s. In a summary of several projects, the same time for each one, without hinting at a winner.

**The text only claims what was verified.** Describe what the feature really does: if the "AI" is a keyword search, write "recommends based on the words in your query", not "artificial intelligence". Do not invent figures, ratings or features.

### 3. Build in Remotion

Copy the template and install. Use a short folder name (`rm`): on Windows, a long path stops Remotion from opening its render browser.

```powershell
Copy-Item -Recurse "<skill>/assets/remotion-template" "<work>/rm"
```

```powershell
npm ci --prefix "<work>/rm"
```

If a Remotion project is already installed, reuse it and add another composition.

1. Copy the screenshots to `public/<folder>/`.
2. Fill in `src/script.json` (or create another and pass it with `--props=path.json`): `brand`, `intro`, `scenes` (`window`, `mosaic`, `phones`) and `outro`. The total length is the sum of the frames. `phones` takes up to 3 vertical screenshots; in `window` scenes, `zoom` and `cursor` use coordinates on the 1920x1080 screenshot.
3. The template gives a first cut. **Then edit `Showcase.tsx`** or create a new composition for what makes the project its own: background motif, transition, the brand's typography and scenes built around its features. Techniques that worked in earlier videos:

- 3D browser windows with a zoom towards the feature being explained.
- A cursor that clicks, animated filters and search boxes, text that types itself and answers that appear.
- A tilted wall of products or cards to show breadth.
- Crops of a screenshot to focus on a panel (chat, cart).
- Phones with mobile screenshots.
- A progress bar and a block in each project's color, in summaries of several projects.

Remotion rules: animate only with `useCurrentFrame()`, `interpolate` and `spring`; no CSS transitions or animations, because they do not render. Use `random("seed")` instead of `Math.random()`, `<Img>` and `staticFile()`.

For features with continuous motion (a game, an animation), record many frames of the element and play them back in sequence.

### 4. Music

```powershell
python -P <skill>/scripts/music.py <script.json> <work>/rm/public/<folder>/music.wav --style energetic
```

Styles: `energetic`, `chiptune`, `soft`. Change `--seed` to vary the noise. For a very distinctive character, adapt the notes and rhythm in `scripts/music.py`. Do not use commercial songs.

### 5. Review before delivering

Run from the `rm` folder. Start with single frames, which are fast (middle and end of each scene, and a cut or two):

```powershell
npx remotion still Showcase out/f.jpg --frame=120 --scale=0.5
```

Look at every image and fix: cut-off or overlapping text, zoom that crops dialogs, cropped cards, floating buttons covering content, screenshots caught while loading, accents drawn badly in decorative fonts. Then render and check the final file:

```powershell
npx remotion render Showcase "<output>.mp4" --crf=19
```

```powershell
python -P <skill>/scripts/review.py "<output>.mp4" <work>/sheet.jpg
```

Check the exact duration, the audio track and the volume (in the delivered videos: mean around -19 dB and peak below 0 dB), and open the contact sheet.

Problems already solved: [references/troubleshooting.md](references/troubleshooting.md).

### 6. Deliver

Send the `.mp4` and summarize in a few lines:

- Duration, format and what it shows.
- **What was tested and what was not.** If you only loaded and captured, say so. Looking at frames and measuring volume is not the same as watching the video play or listening to the audio.
- **Everything you altered to capture:** hidden elements, blocked or redirected requests, test data, the site's fallback used because an API failed.
- Defects of the project that appeared during testing. If the video is for a jury or a client, this matters as much as the video.
- Servers left running and how to stop them.

Keep the editable source if asked: copy the project without `node_modules` or `out` to `video-<slug>/source/`.
