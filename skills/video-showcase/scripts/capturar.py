"""Primera pasada de captura de una web: pantallas de escritorio, vistas de movil e informe.

Uso:  python -P capturar.py <url> <carpeta_salida> [--bloquear host ...] [--ocultar "selector css" ...]

Genera inicio.png, s0..s3.png (1920x1080), m_inicio.png, m_medio.png e info.json.
Solo carga y desplaza la pagina: no hace clics ni envia nada. Las interacciones
(filtros, chat, carrito, juego) van en un script propio de cada proyecto.
"""
import argparse
import asyncio
import json
import os
from urllib.parse import urlparse

from playwright.async_api import async_playwright

# hosts que abririan una conversacion real si un script de interaccion hiciera clic
BLOQUEADOS = ["wa.me", "api.whatsapp.com", "web.whatsapp.com"]


async def recorrer(pg, alto, paso, vista):
    """Desplaza toda la pagina para activar imagenes diferidas y animaciones de entrada."""
    for y in range(0, min(alto, 14000), paso):
        await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
        await pg.wait_for_timeout(180)


async def alto_de(pg):
    return await pg.evaluate("Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")


async def main(a):
    os.makedirs(a.salida, exist_ok=True)
    info = {"url": a.url, "errores": [], "fallos_de_red": []}
    bloqueados = BLOQUEADOS + a.bloquear

    async def filtro(route):
        # se compara el host exacto: filtrar por texto en la URL puede bloquear
        # modulos de la propia web (p. ej. whatsapp.service.js) y romperla
        if urlparse(route.request.url).hostname in bloqueados:
            await route.abort()
        else:
            await route.continue_()

    async with async_playwright() as p:
        b = await p.chromium.launch(channel=a.navegador)
        for movil in (False, True):
            opciones = (dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
                        if movil else dict(viewport={"width": 1600, "height": 900}, device_scale_factor=1.2))
            ctx = await b.new_context(**opciones)
            await ctx.route("**/*", filtro)
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: info["errores"].append(str(e)[:300]))
            pg.on("response", lambda r: r.status >= 400 and info["fallos_de_red"].append(f"{r.status} {r.url[:160]}"))
            r = await pg.goto(a.url, wait_until="load", timeout=60000)
            await pg.wait_for_timeout(a.espera)
            css = "html{scroll-behavior:auto!important}"
            for sel in a.ocultar:
                css += f"{sel}{{visibility:hidden!important}}"
            await pg.add_style_tag(content=css)
            pre = "m_" if movil else ""
            await pg.screenshot(path=f"{a.salida}/{pre}inicio.png")
            alto = await alto_de(pg)
            await recorrer(pg, alto, 500 if not movil else 600, opciones["viewport"]["height"])
            alto = await alto_de(pg)
            tramo = max(alto - opciones["viewport"]["height"], 0)
            puntos = [("medio", 0.4)] if movil else [(f"s{i}", f) for i, f in enumerate([0.14, 0.32, 0.55, 0.8])]
            for nombre, fr in puntos:
                await pg.evaluate(f"window.scrollTo({{top:{int(tramo * fr)},behavior:'instant'}})")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f"{a.salida}/{pre}{nombre}.png")
            if movil:
                info["ancho_movil"] = await pg.evaluate("document.documentElement.scrollWidth")
            else:
                info.update(
                    estado=r.status if r else None,
                    titulo=await pg.title(),
                    alto=alto,
                    encabezados=await pg.evaluate("[...document.querySelectorAll('h1,h2,h3')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()).filter(Boolean).slice(0,30)"),
                    botones=await pg.evaluate("[...new Set([...document.querySelectorAll('button,a[role=button]')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()).filter(Boolean))].slice(0,40)"),
                    colores=await pg.evaluate("""()=>{const n={};for(const e of [...document.querySelectorAll('body *')].slice(0,1500)){const s=getComputedStyle(e);for(const c of [s.backgroundColor,s.color]){if(!/, 0\\)$/.test(c))n[c]=(n[c]||0)+1}}return Object.entries(n).sort((a,b)=>b[1]-a[1]).slice(0,10)}"""),
                    fuentes=await pg.evaluate("[...new Set([...document.querySelectorAll('h1,h2,p,button')].map(e=>getComputedStyle(e).fontFamily))].slice(0,8)"),
                    texto=(await pg.evaluate("document.body.innerText"))[:6000],
                )
            await ctx.close()
        await b.close()
    info["errores"] = sorted(set(info["errores"]))[:15]
    info["fallos_de_red"] = sorted(set(info["fallos_de_red"]))[:15]
    with open(f"{a.salida}/info.json", "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in info.items() if k != "texto"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("salida")
    ap.add_argument("--bloquear", nargs="*", default=[], help="hosts extra que no se deben cargar")
    ap.add_argument("--ocultar", nargs="*", default=[], help="selectores CSS a ocultar (declararlo al entregar)")
    ap.add_argument("--espera", type=int, default=5000, help="ms de espera tras cargar")
    ap.add_argument("--navegador", default="msedge", help="canal de Playwright: msedge o chrome")
    asyncio.run(main(ap.parse_args()))
