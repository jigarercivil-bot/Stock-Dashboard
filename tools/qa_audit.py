"""Data-freshness audit. US: each company's latest period vs its latest SEC filing.
ASX: latest period vs the half-year or year end that should have been reported by now."""
import json, sys, time, collections, datetime as dt
import pandas as pd
import asx_dashboard as a

TODAY = pd.Timestamp(sys.argv[2] if len(sys.argv) > 2 else dt.date.today())
mkts = sys.argv[1].split(",") if len(sys.argv) > 1 else ["US", "AU"]
FORMS = {"10-Q", "10-K", "10-Q/A", "10-K/A", "10-KT", "20-F", "40-F", "20-F/A"}

def ymd(e):
    return datetime_from_epoch(e)

def datetime_from_epoch(e):
    try:
        return pd.Timestamp(int(e), unit="s").strftime("%Y-%m-%d")
    except Exception:
        return None

def yahoo_end(f):
    ends = []
    m = datetime_from_epoch(f.get("mostRecentQuarter")) if f.get("mostRecentQuarter") else None
    if m: ends.append(m)
    for k in ("rev_y", "ni_y"):
        s = f.get(k) or []
        if s: ends.append(pd.Period(s[-1]["p"], "M").end_time.strftime("%Y-%m-%d"))
    return max(ends) if ends else None

for mk in mkts:
    p = a.load_market(mk)
    cols = p["cols"]; rows = {r[cols.index("code")]: dict(zip(cols, r)) for r in p["rows"]}
    fund = p["fund"]
    print(f"\n######## {mk}: built {p.get('builtUtc')}, market date {p.get('marketDate')}")
    print(f"listed {len(rows)}, with financials {len(fund)}, stats {json.dumps(p.get('stats', {}).get('fund'))}")
    ages = collections.Counter()
    for c, f in fund.items():
        fe = str(f.get("fetched") or "")
        try:
            d = (TODAY - pd.Timestamp(fe)).days
            ages["<=7d" if d <= 7 else "8-14d" if d <= 14 else "15-30d" if d <= 30 else ">30d"] += 1
        except Exception:
            ages["unknown"] += 1
    print("financials fetched:", dict(ages))
    miss = collections.Counter()
    for c, f in fund.items():
        for k in ("totalRevenue", "trailingPE", "totalDebt", "totalCash", "freeCashflow", "rev_y", "ni_y", "mostRecentQuarter", "fx"):
            if f.get(k) in (None, [], ""): miss[k] += 1
    print("missing fields:", dict(miss))
    out = collections.defaultdict(list)
    if mk == "US":
        tick = a.sec_ticker_map(); cik_of = {t: c for c, t in tick.items()}
        t_end = time.time() + 25 * 60
        for i, (c, f) in enumerate(sorted(fund.items())):
            if time.time() > t_end:
                out["not checked (time)"].append(c); continue
            ours, yah = a.fund_period_end(f), yahoo_end(f)
            q = (f.get("q") or {}).get("rows") or []
            sec_q = q[-1]["p"] if q else None
            if c not in cik_of:
                out["no SEC record"].append(c); continue
            try:
                sub = a._sec_get(f"https://data.sec.gov/submissions/CIK{cik_of[c]:010d}.json").json()
            except Exception as e:
                out["SEC lookup failed"].append(c); continue
            r = sub.get("filings", {}).get("recent", {})
            latest = None
            for form, rep, fil in zip(r.get("form", []), r.get("reportDate", []), r.get("filingDate", [])):
                if form in FORMS and rep:
                    if latest is None or rep > latest[1]:
                        latest = (form, rep, fil)
            if not latest:
                out["no 10-Q/10-K/20-F filed"].append(c); continue
            form, rep, fil = latest
            tol = pd.Timedelta(days=20)
            ok_all = ours and pd.Timestamp(ours) >= pd.Timestamp(rep) - tol
            ok_y = yah and pd.Timestamp(yah) >= pd.Timestamp(rep) - tol
            tag = f"{c} (filed {form} for {rep} on {fil}; ours {ours}, Yahoo {yah}, SEC quarters {sec_q})"
            if ok_all and ok_y: out["up to date"].append(c)
            elif ok_all: out["up to date via SEC quarters, Yahoo behind"].append(tag)
            else: out["BEHIND latest filing"].append(tag)
            if pd.Timestamp(rep) < TODAY - pd.Timedelta(days=200) and form in ("10-Q", "10-K"):
                out["company hasn't filed for 200+ days"].append(f"{c} (last {form} for {rep})")
    else:
        for c, f in sorted(fund.items()):
            ours = a.fund_period_end(f); yah = yahoo_end(f)
            ry = f.get("rev_y") or f.get("ni_y") or []
            if not ry:
                out["no yearly figures"].append(c); continue
            fy_m = int(ry[-1]["p"][5:7])
            # newest half-year or year end that should be reported by now (half 75 days, year ~3 months)
            cands = []
            for y in range(TODAY.year - 2, TODAY.year + 1):
                for mth, lag in ((fy_m, 95), ((fy_m + 5) % 12 + 1, 80)):
                    end = pd.Period(f"{y}-{mth:02d}", "M").end_time.normalize()
                    if end + pd.Timedelta(days=lag) <= TODAY: cands.append(end)
            exp = max(cands)
            tag = f"{c} (expected {exp:%Y-%m-%d}; ours {ours}, Yahoo {yah}, Eulerpool {((f.get('ep') or {}).get('rows') or [{}])[-1].get('p') if (f.get('ep') or {}).get('rows') else None})"
            if ours and pd.Timestamp(ours) >= exp - pd.Timedelta(days=20): out["up to date"].append(c)
            elif yah and pd.Timestamp(yah) >= exp - pd.Timedelta(days=200): out["one period behind"].append(tag)
            else: out["BEHIND by a year or more"].append(tag)
    print("summary:", {k: len(v) for k, v in out.items()})
    for k, v in out.items():
        if k in ("up to date",): continue
        print(f"--- {k} ({len(v)})")
        for x in v[:60]: print("   ", x)
