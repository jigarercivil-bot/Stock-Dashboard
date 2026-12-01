import collections, asx_dashboard as a
for mk in ["AU", "US"]:
    p = a.load_market(mk); cols = p["cols"]; ci, si, gi = cols.index("code"), cols.index("sector"), cols.index("group")
    fund = p["fund"]
    c = collections.Counter((r[si], r[gi]) for r in p["rows"] if r[ci] in fund)
    print(f"#### {mk}")
    for (s, g), n in sorted(c.items()):
        print(f"  {n:5d}  {s} | {g}")
