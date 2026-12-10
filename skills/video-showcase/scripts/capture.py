"""First capture pass of a website: desktop screenshots, mobile views and a report.

Usage:  python -P capture.py <url> <out_dir> [--block host ...] [--hide "css selector" ...]

Writes home.png, s0..s3.png (1920x1080), m_home.png, m_mid.png and info.json.
It only loads and scrolls the page: it never clicks or submits anything. Interactions
(filters, chat, cart, game) belong in a project-specific script.
"""
import argparse
import asyncio
import json
import os
from urllib.parse import urlparse

from playwright.async_api import async_playwright

# hosts that would open a real conversation if an interaction script clicked through
BLOCKED = ["wa.me", "api.whatsapp.com", "web.whatsapp.com"]


async def scroll_through(pg, height, step):
    """Scroll the whole page to trigger lazy images and entrance animations."""
    for y in range(0, min(height, 14000), step):
        await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
        await pg.wait_for_timeout(180)


async def page_height(pg):
    return await pg.evaluate("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")


async def main(a):
    os.makedirs(a.out_dir, exist_ok=True)
    info = {"url": a.url, "errors": [], "network_failures": []}
    blocked = BLOCKED + a.block

    async def route_filter(route):
        # match the exact host: filtering by substring of the URL can also block
        # the site's own modules (e.g. whatsapp.service.js) and break it
        if urlparse(route.request.url).hostname in blocked:
            await route.abort()
        else:
            await route.continue_()

    async with async_playwright() as p:
        b = await p.chromium.launch(channel=a.browser)
        for mobile in (False, True):
            options = (dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
                       if mobile else dict(viewport={"width": 1600, "height": 900}, device_scale_factor=1.2))
            ctx = await b.new_context(**options)
            await ctx.route("**/*", route_filter)
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: info["errors"].append(str(e)[:300]))
            pg.on("response", lambda r: r.status >= 400 and info["network_failures"].append(f"{r.status} {r.url[:160]}"))
            r = await pg.goto(a.url, wait_until="load", timeout=60000)
            await pg.wait_for_timeout(a.wait)
            css = "html{scroll-behavior:auto!important}"
            for sel in a.hide:
                css += f"{sel}{{visibility:hidden!important}}"
            await pg.add_style_tag(content=css)
            prefix = "m_" if mobile else ""
            await pg.screenshot(path=f"{a.out_dir}/{prefix}home.png")
            height = await page_height(pg)
            await scroll_through(pg, height, 600 if mobile else 500)
            height = await page_height(pg)
            span = max(height - options["viewport"]["height"], 0)
            points = [("mid", 0.4)] if mobile else [(f"s{i}", f) for i, f in enumerate([0.14, 0.32, 0.55, 0.8])]
            for name, frac in points:
                await pg.evaluate(f"window.scrollTo({{top:{int(span * frac)},behavior:'instant'}})")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f"{a.out_dir}/{prefix}{name}.png")
            if mobile:
                info["mobile_width"] = await pg.evaluate("document.documentElement.scrollWidth")
            else:
                info.update(
                    status=r.status if r else None,
                    title=await pg.title(),
                    height=height,
                    headings=await pg.evaluate("[...document.querySelectorAll('h1,h2,h3')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()).filter(Boolean).slice(0,30)"),
                    buttons=await pg.evaluate("[...new Set([...document.querySelectorAll('button,a[role=button]')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()).filter(Boolean))].slice(0,40)"),
                    colors=await pg.evaluate("""()=>{const n={};for(const e of [...document.querySelectorAll('body *')].slice(0,1500)){const s=getComputedStyle(e);for(const c of [s.backgroundColor,s.color]){if(!/, 0\\)$/.test(c))n[c]=(n[c]||0)+1}}return Object.entries(n).sort((a,b)=>b[1]-a[1]).slice(0,10)}"""),
                    fonts=await pg.evaluate("[...new Set([...document.querySelectorAll('h1,h2,p,button')].map(e=>getComputedStyle(e).fontFamily))].slice(0,8)"),
                    text=(await pg.evaluate("document.body.innerText"))[:6000],
                )
            await ctx.close()
        await b.close()
    info["errors"] = sorted(set(info["errors"]))[:15]
    info["network_failures"] = sorted(set(info["network_failures"]))[:15]
    with open(f"{a.out_dir}/info.json", "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in info.items() if k != "text"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("out_dir")
    ap.add_argument("--block", nargs="*", default=[], help="extra hosts that must not be loaded")
    ap.add_argument("--hide", nargs="*", default=[], help="CSS selectors to hide (disclose this when delivering)")
    ap.add_argument("--wait", type=int, default=5000, help="ms to wait after load")
    ap.add_argument("--browser", default="msedge", help="Playwright channel: msedge or chrome")
    asyncio.run(main(ap.parse_args()))
