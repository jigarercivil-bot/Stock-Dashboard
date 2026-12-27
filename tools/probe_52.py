import asx_dashboard as a
for mk in ["AU", "US"]:
    p = a.load_market(mk); cols = p["cols"]
    print(mk, "built", p.get("builtUtc"), "has cols:", [c for c in cols if c in ("hi52","lo52","offhi","offlo","newhi","newlo")])
    rows = [dict(zip(cols, r)) for r in p["rows"]]
    n = sum(1 for r in rows if r.get("hi52") is not None)
    print("  rows", len(rows), "with hi52", n, "newhi today", sum(1 for r in rows if r.get("newhi")), "newlo", sum(1 for r in rows if r.get("newlo")))
    for r in rows[:3]: print("  ", r.get("code"), r.get("price"), r.get("hi52"), r.get("lo52"), r.get("offhi"))
