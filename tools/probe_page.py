import asyncio, sys, time
from playwright.async_api import async_playwright
async def main(path):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for label, vp, mobile in [("desktop", {"width":1300,"height":900}, False), ("phone", {"width":390,"height":844}, True)]:
            ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
            pg = await ctx.new_page(); errs=[]
            pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
            pg.on("console", lambda m: errs.append("CONSOLE " + m.text) if m.type == "error" else None)
            if mobile:
                cdp = await ctx.new_cdp_session(pg); await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            for h in ["#/AU/brief", "#/AU/value", "#/US/value", "#/US/brief", "#/US/company/AAPL", "#/AU/company/CBA"]:
                t = time.time()
                await pg.goto("file://" + path + h, wait_until="load", timeout=180000)
                await pg.wait_for_function("document.getElementById('lede') && document.getElementById('lede').innerText.length>0 || document.querySelector('.dial-side')", timeout=120000)
                print(label, h, f"{time.time()-t:.1f}s", (await pg.evaluate("(document.getElementById('lede')||{}).innerText||''"))[:120].replace("\n"," "))
            mem = await pg.evaluate("performance.memory ? Math.round(performance.memory.usedJSHeapSize/1e6) : -1")
            print(label, "JS heap MB", mem)
            for e in errs[:15]: print(label, e[:500])
            await ctx.close()
        await b.close()
asyncio.run(main(sys.argv[1]))
