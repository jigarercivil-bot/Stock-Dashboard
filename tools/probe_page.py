import asyncio, sys
from playwright.async_api import async_playwright
async def main(path):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1300,"height":900}); errs=[]
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        pg.on("console", lambda m: errs.append("CONSOLE " + m.type + " " + m.text) if m.type in ("error",) else None)
        for h in ["#/AU/brief", "#/AU/value", "#/US/value", "#/US/brief"]:
            await pg.goto("file://" + path + h); await pg.wait_for_timeout(2500)
            print(h, "lede:", (await pg.evaluate("(document.getElementById('lede')||{}).innerText||''"))[:160].replace("\n"," "))
        for e in errs[:20]: print(e[:600])
        await b.close()
asyncio.run(main(sys.argv[1]))
