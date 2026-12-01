import json, pandas as pd, asx_dashboard as a
for mk in ["AU", "US"]:
    p = a.load_market(mk); fund = p["fund"]; md = pd.Timestamp(p["marketDate"])
    dis = sum(1 for f in fund.values() if (f.get("ep") or {}).get("disagree"))
    old, none = 0, 0; ages = []
    for c, f in fund.items():
        e = a.fund_period_end(f)
        if not e: none += 1; continue
        age = (md - pd.Timestamp(e)).days; ages.append(age)
        if age > 460: old += 1
    pg = sum(1 for f in fund.values() if (mk == "AU" and (f.get("ep") or {}).get("ok")) or (mk == "US" and (f.get("q") or {}).get("rows")))
    print(mk, "companies", len(fund), "disagree", dis, "older than 15 months", old, "no dates", none, "with newer-period data", pg)
