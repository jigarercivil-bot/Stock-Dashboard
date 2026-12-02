import json, collections, asx_dashboard as a
for mk in ["AU", "US"]:
    p = a.load_market(mk)
    tot = len(json.dumps(p, separators=(",", ":")))
    print(f"## {mk} total {tot/1e6:.1f} MB")
    for k, v in sorted(p.items(), key=lambda kv: -len(json.dumps(kv[1], separators=(",", ":")))):
        n = len(json.dumps(v, separators=(",", ":")))
        if n > 50000: print(f"  {k}: {n/1e6:.2f} MB")
    fs = collections.Counter()
    for f in p["fund"].values():
        for k, v in f.items(): fs[k] += len(json.dumps(v, separators=(",", ":")))
    print("  fund fields:", ", ".join(f"{k} {v/1e6:.2f}" for k, v in fs.most_common(25)))
    if "hist" in p:
        print("  hist sample:", str(list(p["hist"].items())[:1])[:200])
