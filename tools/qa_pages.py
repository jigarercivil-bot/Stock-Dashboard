import asyncio, sys, re
from playwright.async_api import async_playwright
VIEWS = ["brief", "moves", "value", "buffett", "watch", "portfolio"]
async def main(base):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for label, vp in [("desktop", {"width":1300,"height":900}), ("phone", {"width":390,"height":844})]:
            pg = await b.new_page(viewport=vp); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for mk in ["US", "AU"]:
                for v in VIEWS + (["berkshire"] if mk == "US" else []):
                    await pg.goto(base + f"#/{mk}/{v}"); await pg.wait_for_timeout(2500)
                    txt = await pg.evaluate("document.querySelector('main') ? document.querySelector('main').innerText : document.body.innerText")
                    bad = sorted(set(re.findall(r"\b(NaN|undefined|Infinity|null)\b", txt)))
                    sw = await pg.evaluate("document.documentElement.scrollWidth")
                    print(label, mk, v, "chars", len(txt), "bad", bad, "scrollW", sw)
                codes = await pg.evaluate(f"(()=>{{const m=D.markets.find(m=>m.id==='{mk}'); return Object.keys(m.fund||{{}}).sort(()=>Math.random()-0.5).slice(0,12)}})()")
                for c in codes:
                    await pg.goto(base + f"#/{mk}/company/{c}"); await pg.wait_for_timeout(1800)
                    txt = await pg.evaluate("document.querySelector('main').innerText")
                    bad = sorted(set(re.findall(r"\b(NaN|undefined|Infinity)\b", txt)))
                    if bad or len(txt) < 500: print(label, mk, "company", c, "chars", len(txt), "bad", bad)
            print(label, "ERRORS", errs[:10])
            await pg.close()
        await b.close()
asyncio.run(main(sys.argv[1]))
