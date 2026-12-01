import json, time, asx_dashboard as a, pandas as pd
a.INS_FILE = a.CACHE / "insider_probe.json"
p = a.load_market("US"); fund = p["fund"]
t0 = time.time()
ins = a.sec_insiders(p["marketDate"], set(fund), 6)
print("insider secs", round(time.time() - t0), "companies", len(ins))
top = sorted(ins.items(), key=lambda kv: -kv[1]["buyVal"])[:8]
for c, v in top:
    print("  BUY", c, v["buyVal"], v["buyers"][:3], v["recent"][0])
for mk, codes in [("AU", ["BHP", "CBA", "WTC", "PLS", "WES", "29M", "XRO", "JBH"]), ("US", ["AAPL", "MSFT", "KO", "JPM", "XOM", "NVDA", "WMT", "HRTG"])]:
    q = a.load_market(mk); cols = q["cols"]; rows = {r[cols.index("code")]: dict(zip(cols, r)) for r in q["rows"]}
    ymap = {c: rows[c]["yahoo"] for c in codes if c in rows}
    closes = a.monthly_closes(mk + "probe", list(ymap.values()))
    for c in codes:
        if c not in rows or c not in q["fund"]: print(" ", c, "missing"); continue
        r = rows[c]; f = q["fund"][c]
        vh = a.valuation_history(f, closes.get(ymap[c]) or {}, r["price"], r["mcap"])
        print(f"  {mk} {c}: price {r['price']} pe_now {f.get('trailingPE')} pb_now {f.get('priceToBook')} | vh {json.dumps(vh)[:300]}")
