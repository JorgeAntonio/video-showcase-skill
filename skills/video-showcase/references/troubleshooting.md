# Problems that already came up, and their fixes

| Symptom | Cause and fix |
|---|---|
| `Failed to launch the browser process` with `ENOENT` on `chrome-headless-shell.exe` (Windows) | The path inside `node_modules/.remotion` exceeds 260 characters. Put the Remotion project in a short path (for example `<temp>/rm`) |
| Remotion's browser fails to start on Linux with errors about missing `.so` files | Install the system libraries Remotion lists for Linux (Debian/Ubuntu: `sudo apt install libnss3 libdbus-1-3 libatk1.0-0 libgbm-dev libasound2t64 libxrandr2 libxkbcommon-dev libxfixes3 libxcomposite1 libxdamage1 libatk-bridge2.0-0 libpango-1.0-0 libcairo2 libcups2`; on Ubuntu before 24.04 the package is `libasound2`). See https://www.remotion.dev/docs/miscellaneous/linux-dependencies |
| `capture.py`: "No browser could be launched" | Install one: `python -m playwright install chromium` (on Linux add `--with-deps` if system libraries are missing) |
| `capture.py` refuses a URL | Only `http(s)` is accepted and private-network addresses need `--allow-private`; `localhost` is always allowed |
| `python` not found on macOS or Linux | Use `python3` and `pip3` (or `python3 -m pip`) |
| Loading never finishes with `networkidle` | Use `wait_until="load"` and wait for specific elements |
| The screenshot is taken before the AI answers | Wait with `expect_response` or until the text appears |
| An external API is very slow | It can be blocked so the site shows its own fallback; say so when delivering |
| The site stops working after blocking WhatsApp | A substring filter also blocked one of the site's own modules (`whatsapp.service`). Filter by exact host (what `capture.py` does) |
| `curl` fails but the site exists | Check it in a browser before calling it down |
| The local frontend cannot reach its API | It asks for `localhost` while the server listens on `127.0.0.1`. Redirect only in the capture script and disclose it |
| `npm` fails with ECONNRESET | `npm ci --maxsockets=4 --fetch-retries=8` (what `setup.py` already uses) |
| Broken quotes when creating files from the terminal | Create files with the file-writing tool, not heredocs |
| Cropped cards or a button that is not found | Adjust the selector and capture each card as an element (`locator.screenshot`) |
| A floating button covers content | Hide it only in those screenshots (`--hide`) and mention it. If it covers something on the real site, report it as a defect |
| Zoom cuts off dialogs pinned to an edge | Anchor the scaling to that edge, for example `transformOrigin: "0 100%"` |
| A pixel font draws accented capitals badly | Draw the accent separately or use another font for those words |
| Marking mobile as fine without looking closely | Review the mobile screenshots at full size: look for clipped titles and text over images |
| `review.py` reports "no audible audio track" | The music file is missing from `public/<folder>/` or the `music` key in the script does not match its name |
