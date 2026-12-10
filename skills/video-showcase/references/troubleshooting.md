# Problems that already came up, and their fixes

| Symptom | Cause and fix |
|---|---|
| `Failed to launch the browser process` with `ENOENT` on `chrome-headless-shell.exe` | On Windows, the path inside `node_modules/.remotion` exceeds 260 characters. Put the Remotion project in a short path (for example `<temp>/rm`) |
| Python cannot find Playwright | `python -I` hides user-installed packages. Use `python -P` to run your own scripts |
| Loading never finishes with `networkidle` | Use `wait_until="load"` and wait for specific elements |
| The screenshot is taken before the AI answers | Wait with `expect_response` or until the text appears |
| An external API is very slow | It can be blocked so the site shows its own fallback; say so when delivering |
| The site stops working after blocking WhatsApp | A substring filter also blocked one of the site's own modules (`whatsapp.service`). Filter by exact host |
| `curl` fails but the site exists | Check it in a browser before calling it down |
| The local frontend cannot reach its API | It asks for `localhost` while the server listens on `127.0.0.1`. Redirect only in the capture script and disclose it |
| `npm` fails with ECONNRESET | `npm ci --maxsockets=4 --fetch-retries=8` |
| Broken quotes when creating files from the terminal | Create files with the file-writing tool, not heredocs |
| Cropped cards or a button that is not found | Adjust the selector and capture each card as an element (`locator.screenshot`) |
| A floating button covers content | Hide it only in those screenshots and mention it. If it covers something on the real site, report it as a defect |
| Zoom cuts off dialogs pinned to an edge | Anchor the scaling to that edge, for example `transformOrigin: "0 100%"` |
| A pixel font draws accented capitals badly | Draw the accent separately or use another font for those words |
| Marking mobile as fine without looking closely | Review the mobile screenshots at full size: look for clipped titles and text over images |
