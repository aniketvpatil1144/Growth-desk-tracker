"""Generate the dummy dataset for Growth Desk: Revenue, Forecast & DSO Tracker (sample digital agency).

Every name and number here is made up. Run:  python generate_data.py
It writes the CSV files to ./data and is fully repeatable (fixed seed).
"""
import csv, json, os, random, sys
from datetime import date, timedelta

OUT = sys.argv[1] if len(sys.argv) > 1 else "data"
JSON_OUT = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
R = random.Random(2026)

# ---------------- calendar: FY 2026-27 (Apr 2026 - Mar 2027) ----------------
FY = [(2026, m) for m in range(4, 13)] + [(2027, m) for m in range(1, 4)]
PRE = [(2026, 1), (2026, 2), (2026, 3)]          # prior-year months, invoices only
ACT = 8                                           # Apr-Nov 2026 have actuals
AS_OF = date(2026, 11, 30)                        # data snapshot date
MLAB = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
def first(ym): return date(ym[0], ym[1], 1)
def mstr(ym): return f"{ym[0]}-{ym[1]:02d}-01"
def mdays(ym):
    n = (ym[0] + (ym[1] == 12), ym[1] % 12 + 1)
    return (first(n) - first(ym)).days

# ---------------- verticals ----------------
# id, name, lead, base range (Rs L / month), festive uplift, other direct cost %, headcount by month, cost per head (Rs L)
V = [
    ("PM", "Performance Marketing", "Lead A", (2.0, 7.5), .22, .08, [14]*12, 1.15),
    ("MM", "Marketplace Management", "Lead B", (1.5, 5.0), .25, .05, [16]*12, .95),
    ("CS", "Creative Studio", "Lead C", (1.0, 3.2), .08, .12, [18]*5 + [21]*7, 1.00),
    ("SC", "SEO & Content", "Lead D", (.8, 2.6), .00, .06, [8]*12, 1.05),
    ("IM", "Influencer Marketing", "Lead E", (1.5, 5.5), .30, .38, [7]*6 + [5]*6, 1.10),
    ("AT", "Analytics & Tech", "Lead F", (1.2, 3.6), .00, .04, [5]*12, 1.35),
]
VI = {v[0]: i for i, v in enumerate(V)}
SCOPE = {
    "PM": ["Meta and Google ads", "Amazon ads", "Quick-commerce ads", "Search and shopping ads"],
    "MM": ["Amazon account management", "Flipkart account management", "Quick-commerce listing and ops", "Myntra catalogue and ops"],
    "CS": ["Social media creatives", "Product photography", "A+ content design", "Brand film"],
    "SC": ["SEO retainer", "Blog and content", "Marketplace SEO"],
    "IM": ["Influencer campaign", "Creator programme", "UGC videos"],
    "AT": ["Power BI reporting", "Dashboard setup", "Data pipeline and automation"],
}

# ---------------- clients (invented, generic names) ----------------
IND = ["Skincare", "Haircare", "Snacks", "Beverages", "Fashion", "Footwear", "Home decor",
       "Electronics", "Baby care", "Pet care", "Fitness", "Jewellery"]
CITY = ["Mumbai", "Delhi", "Bengaluru", "Pune", "Hyderabad", "Chennai", "Ahmedabad", "Kolkata"]
clients = []
for k, ind in enumerate(IND):
    for j, L in enumerate("ABCD"):
        cid = f"C{len(clients)+1:02d}"
        clients.append(dict(client_id=cid, client=f"{ind} brand {L}", industry=ind,
                            city=R.choice(CITY), client_since=None, slow=False))
R.shuffle(clients)
for i, c in enumerate(clients): c["client_id"] = f"C{i+1:02d}"
existing, new = clients[:40], clients[40:]
for c in existing:
    c["client_since"] = date(R.choice([2023, 2024, 2025]), R.randint(1, 12), 1)
for c in existing[5:8]: c["slow"] = True          # three slow payers
existing[8]["dispute"] = True                      # one client disputes its Jul-Aug invoices
new_start = [2, 3, 3, 4, 5, 5, 6, 6]               # Jun-Oct 2026
for c, s in zip(new, new_start): c["client_since"] = first(FY[s])

# ---------------- engagement lines ----------------
lines = []
def add(c, vid, cat, typ, s, e, base, stage="Active", prob=None, scope=None):
    lines.append(dict(line_id=f"L{len(lines)+1:03d}", client=c, vid=vid, cat=cat, type=typ, start=s, end=e,
                      base=base, stage=stage, prob=prob, scope=scope or R.choice(SCOPE[vid]), act=[0]*12))
ee = {"PM": 15, "MM": 14, "CS": 9, "SC": 7, "IM": 6, "AT": 5}
pool = existing[:]
for vid, n in ee.items():
    lo, hi = V[VI[vid]][3]
    for k in range(n):
        c = pool[(k * 7 + VI[vid] * 5) % len(pool)]
        typ = "Retainer" if not (vid in ("CS", "IM") and k % 3 == 2) else "Project"
        add(c, vid, "EE", typ, 0, 11, round(R.uniform(lo, hi), 2))
# the biggest influencer client leaves after July; two smaller exits
im = max([l for l in lines if l["vid"] == "IM"], key=lambda l: l["base"]); im["base"] = 6.8; im["end"] = 3; im["churn"] = True
[l for l in lines if l["vid"] == "SC"][2].update(end=2, churn=True)
[l for l in lines if l["vid"] == "CS"][1].update(end=5, churn=True)
en = [("PM", 3), ("PM", 5), ("MM", 2), ("MM", 6), ("CS", 3), ("CS", 4), ("CS", 6), ("SC", 4), ("SC", 7), ("IM", 5), ("AT", 2), ("AT", 6)]
for k, (vid, s) in enumerate(en):
    lo, hi = V[VI[vid]][3]
    c = existing[(k * 11 + 3) % 40]
    typ = "One-time" if (vid == "AT" and s == 6) or (vid == "CS" and s == 6) else ("Project" if vid in ("CS", "IM") else "Retainer")
    e = s if typ == "One-time" else (min(11, s + 3) if typ == "Project" else 11)
    add(c, vid, "EN", typ, s, e, round(R.uniform(lo, hi) * .8, 2))
nn = [("PM", 0), ("MM", 1), ("PM", 2), ("CS", 3), ("IM", 4), ("PM", 5), ("SC", 6), ("MM", 7), ("AT", 3), ("CS", 6), ("IM", 1)]
for vid, k in nn:
    c = new[k]; s = new_start[k]
    lo, hi = V[VI[vid]][3]
    typ = "Project" if vid in ("CS", "IM") else "Retainer"
    add(c, vid, "NN", typ, s, min(11, s + 4) if typ == "Project" else 11, round(R.uniform(lo, hi) * .75, 2))
# pipeline: proposals expected to start Dec-Feb (no actuals yet)
props = [("PM", 8, .6, "EN"), ("PM", 9, .4, "NN"), ("MM", 8, .7, "EN"), ("MM", 10, .3, "NN"), ("CS", 8, .5, "EN"),
         ("CS", 9, .35, "NN"), ("SC", 9, .5, "EN"), ("IM", 8, .45, "NN"), ("IM", 10, .25, "NN"), ("AT", 8, .75, "EN"),
         ("AT", 9, .4, "EN"), ("PM", 10, .3, "NN")]
for k, (vid, s, p, cat) in enumerate(props):
    lo, hi = V[VI[vid]][3]
    c = new[k % 8] if cat == "NN" else existing[(k * 13 + 1) % 40]
    add(c, vid, cat, "Retainer" if vid not in ("CS", "IM") else "Project", s, 11 if vid not in ("CS", "IM") else min(11, s + 3),
        round(R.uniform(lo, hi) * 1.4, 2), stage="Proposal", prob=p)

# ---------------- true monthly values ----------------
def season(vid, i):
    f = V[VI[vid]][4]
    return 1 + (f if i == 6 else f * .7 if i == 7 else f * .25 if i == 5 else 0)
def expected(l, i, plan=False):
    """Value the line should bill in month i, with no noise."""
    if i < l["start"] or (i > l["end"] and not plan): return 0.0
    g = 1.012 ** i if l["type"] == "Retainer" else 1.0
    v = l["base"] * g * season(l["vid"], i)
    if l["type"] == "Project": v *= [1.25, 1.0, .9, .85, .8][min(4, i - l["start"])]
    if l["type"] == "One-time": v *= 2.4
    return v
for l in lines:
    if l["stage"] != "Active": continue
    for i in range(ACT):
        v = expected(l, i)
        if v: l["act"][i] = round(v * (1 + R.gauss(0, .035 if l["type"] == "Retainer" else .07)) * 1e5, -2)
# latest forecast (cycle Nov 2026) for Dec-Mar
for l in lines:
    l["fc"] = [0]*12
    for i in range(ACT, 12):
        v = expected(l, i)
        if v: l["fc"][i] = round(v * (1.02 + R.gauss(0, .02)) * 1e5, -2)

# ---------------- targets (annual plan) ----------------
PLAN_EN = {"PM": 6.8, "MM": 5.6, "CS": 4.6, "SC": 2.2, "IM": 3.4, "AT": 2.6}
PLAN_NN = {"PM": 10.5, "MM": 6.5, "CS": 3.6, "SC": 2.6, "IM": 5.8, "AT": 1.6}
targets = []
for v in V:
    vid = v[0]
    for i, ym in enumerate(FY):
        ee_t = sum(expected(l, i, plan=True) for l in lines if l["vid"] == vid and l["cat"] == "EE") * 1.025
        en_t = PLAN_EN[vid] * min(1, max(0, (i - 1) / 4))
        nn_t = PLAN_NN[vid] * min(1, max(0, i / 6)) * season(vid, i)
        for cat, t in (("EE", ee_t), ("EN", en_t), ("NN", nn_t)):
            targets.append(dict(month=mstr(ym), vertical_id=vid, category=cat, target_inr=int(round(t * 1e5, -3))))

# ---------------- forecast snapshots (cycle C forecasts C+1..C+4) ----------------
snaps = []
def truth(l, i):
    if i < ACT: return l["act"][i] if (i <= l["end"] and i >= l["start"]) else expected(l, i, plan=True) * 1e5
    return l["fc"][i]
for c in range(-1, ACT):
    cyc = (2026, 3) if c < 0 else FY[c]
    sd = .03
    shock = {v[0]: R.gauss(.07 if c < 2 else .035 if c < 5 else 0, .05 if c < 2 else .03 if c < 5 else .02) for v in V}
    for l in lines:
        for h in range(1, 5):
            i = c + h
            if i < 0 or i > 11: continue
            if l["stage"] == "Proposal":
                if c < 5 or i < l["start"] or i > l["end"]: continue
                val = expected(l, i) * 1e5
            else:
                known_start = l["start"] - 2
                if i < l["start"] or c < known_start: continue
                if i > l["end"] and c >= l["end"]: continue   # exit already known
                base = truth(l, i)
                if not base: continue
                bias = .07 if (i in (6, 7) and l["vid"] in ("PM", "IM", "MM")) else .01
                val = base * (1 + bias + shock[l["vid"]] * (1 + .3 * (h - 1)) + R.gauss(0, sd))
            if c == ACT - 1 and l["stage"] == "Active": val = l["fc"][i]
            snaps.append(dict(cycle_month=mstr(cyc), line_id=l["line_id"], forecast_month=mstr(FY[i]),
                              horizon_months=h, stage=l["stage"], forecast_inr=int(round(val, -2))))
# 1-month-ahead forecast per line and month (used for accuracy)
f1 = {(s["line_id"], s["forecast_month"]): s["forecast_inr"] for s in snaps if s["horizon_months"] == 1 and s["stage"] == "Active"}

# ---------------- forecast submissions (due on the 25th) ----------------
subs = []
late = {("IM", 4), ("IM", 5), ("CS", 0), ("SC", 1), ("PM", 0), ("MM", 2), ("IM", 1)}
for c in range(ACT):
    ym = FY[c]
    for v in V:
        d = R.randint(29, 31) if (v[0], c) in late else R.randint(19, 25)
        d = min(d, mdays(ym))
        sub = date(ym[0], ym[1], d)
        subs.append(dict(cycle_month=mstr(ym), vertical_id=v[0], due_date=str(date(ym[0], ym[1], 25)),
                         submitted_on=str(sub), approved_on=str(sub + timedelta(days=R.randint(1, 3))),
                         status="Late" if d > 25 else "On time"))

# ---------------- invoices (billed in advance on the 1st, 30-day terms) ----------------
invoices = []
pay = {c["client_id"]: (R.uniform(105, 150) if c["slow"] else R.uniform(30, 62)) for c in clients}
def add_inv(l, ym, amt, fest):
    d0 = first(ym); due = d0 + timedelta(days=30)
    days = max(5, int(round(pay[l["client"]["client_id"]] + (16 if fest else 0) + R.gauss(0, 6))))
    pd = d0 + timedelta(days=days)
    if l["client"].get("dispute") and ym in ((2026, 7), (2026, 8)): pd = date(2027, 1, 1)   # still unpaid
    invoices.append(dict(invoice_id=f"INV{len(invoices)+1:05d}", line_id=l["line_id"], client_id=l["client"]["client_id"],
                         vertical_id=l["vid"], invoice_date=str(d0), due_date=str(due), amount_inr=int(amt),
                         paid_date=str(pd) if pd <= AS_OF else "", status="Paid" if pd <= AS_OF else ("Overdue" if due < AS_OF else "Not due")))
for l in lines:
    if l["stage"] != "Active": continue
    if l["cat"] == "EE" and l["type"] == "Retainer":
        for k, ym in enumerate(PRE):
            add_inv(l, ym, round(l["base"] * 1.012 ** (k - 3) * 1e5, -2), False)
    for i in range(ACT):
        if l["act"][i]: add_inv(l, FY[i], l["act"][i], i in (5, 6, 7))

# ---------------- P&L by vertical (direct costs) ----------------
# headcount is sized so each vertical lands near a realistic gross margin
GM = {"PM": .42, "MM": .36, "CS": .12, "SC": .20, "IM": .18, "AT": .40}
STEP = {"CS": (5, 3), "IM": (6, -3)}               # CS hires 3 from Sep, IM drops 3 from Oct
pnl = []
for v in V:
    vid = v[0]
    avg = sum(l["act"][i] for l in lines if l["vid"] == vid for i in range(ACT)) / ACT
    hc0 = round(avg * (1 - GM[vid] - v[5]) / (v[7] * 1e5))
    hcs = [hc0 + (STEP[vid][1] if vid in STEP and i >= STEP[vid][0] else 0) for i in range(12)]
    v = v[:6] + (hcs,) + v[7:]
    for i, ym in enumerate(FY):
        rev = sum((l["act"][i] if i < ACT else l["fc"][i]) for l in lines if l["vid"] == vid and l["stage"] == "Active")
        hc = v[6][i]
        people = round(hc * v[7] * 1e5 * (1 + .004 * i) * (1 + R.gauss(0, .01)), -2)
        other = round(rev * v[5] * (1 + R.gauss(0, .05)), -2)
        pnl.append(dict(month=mstr(ym), vertical_id=vid, basis="Actual" if i < ACT else "Plan", headcount=hc,
                        revenue_inr=int(rev), people_cost_inr=int(people), other_direct_cost_inr=int(other)))

# ---------------- write CSV files ----------------
def w(name, rows, cols):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols); wr.writeheader()
        for r in rows: wr.writerow({k: r[k] for k in cols})
w("dim_vertical.csv", [dict(vertical_id=v[0], vertical=v[1], vertical_lead=v[2]) for v in V], ["vertical_id", "vertical", "vertical_lead"])
w("dim_client.csv", [dict(c, client_since=str(c["client_since"])) for c in sorted(clients, key=lambda c: c["client_id"])],
  ["client_id", "client", "industry", "city", "client_since"])
w("dim_month.csv", [dict(month=mstr(ym), month_label=f"{MLAB[i]} {ym[0]}", fy="FY 2026-27", fy_month_no=i + 1, quarter=f"Q{i//3+1}",
                         days=mdays(ym), is_actual=int(i < ACT)) for i, ym in enumerate(FY)],
  ["month", "month_label", "fy", "fy_month_no", "quarter", "days", "is_actual"])
w("engagement_lines.csv", [dict(line_id=l["line_id"], client_id=l["client"]["client_id"], vertical_id=l["vid"], scope=l["scope"],
                                engagement_type=l["type"], category=l["cat"], stage=("Ended" if l.get("churn") else l["stage"]),
                                start_month=mstr(FY[l["start"]]), end_month=mstr(FY[l["end"]]), win_probability=l["prob"] if l["prob"] else "")
                           for l in lines],
  ["line_id", "client_id", "vertical_id", "scope", "engagement_type", "category", "stage", "start_month", "end_month", "win_probability"])
w("revenue_actuals.csv", [dict(month=mstr(FY[i]), line_id=l["line_id"], actual_inr=int(l["act"][i])) for l in lines for i in range(ACT) if l["act"][i]],
  ["month", "line_id", "actual_inr"])
w("targets.csv", targets, ["month", "vertical_id", "category", "target_inr"])
w("forecast_snapshots.csv", snaps, ["cycle_month", "line_id", "forecast_month", "horizon_months", "stage", "forecast_inr"])
w("forecast_submissions.csv", subs, ["cycle_month", "vertical_id", "due_date", "submitted_on", "approved_on", "status"])
w("invoices.csv", invoices, ["invoice_id", "line_id", "client_id", "vertical_id", "invoice_date", "due_date", "amount_inr", "paid_date", "status"])
w("pnl_monthly.csv", pnl, ["month", "vertical_id", "basis", "headcount", "revenue_inr", "people_cost_inr", "other_direct_cost_inr"])

# ---------------- compact JSON for the web dashboard ----------------
if JSON_OUT:
    ci = {c["client_id"]: i for i, c in enumerate(sorted(clients, key=lambda c: c["client_id"]))}
    CL = [[c["client"], c["industry"]] for c in sorted(clients, key=lambda c: c["client_id"])]
    inv_by = {}
    for x in invoices:
        y, m = int(x["invoice_date"][:4]), int(x["invoice_date"][5:7])
        k = (y - 2026) * 12 + m - 4                     # -3..7
        days = (date.fromisoformat(x["paid_date"]) - date.fromisoformat(x["invoice_date"])).days if x["paid_date"] else None
        inv_by.setdefault(x["line_id"], {})[k] = (x["amount_inr"], days)
    LJ = []
    for l in lines:
        iv = inv_by.get(l["line_id"], {})
        LJ.append(dict(c=ci[l["client"]["client_id"]], v=VI[l["vid"]], k=l["cat"], t=l["type"], st=("Ended" if l.get("churn") else l["stage"]), s=l["scope"],
                       p=l["prob"], a=[int(x) for x in l["act"][:ACT]], f=[int(x) for x in l["fc"][ACT:]],
                       f1=[f1.get((l["line_id"], mstr(FY[i])), 0) for i in range(ACT)],
                       pre=[iv.get(k, (0, None))[0] for k in (-3, -2, -1)],
                       pd=[iv.get(k, (0, None))[1] for k in range(-3, ACT)], id=l["line_id"]))
    T = [[[0]*12 for _ in range(3)] for _ in V]
    for t in targets:
        i = FY.index((int(t["month"][:4]), int(t["month"][5:7])))
        T[VI[t["vertical_id"]]]["EE EN NN".split().index(t["category"])][i] = t["target_inr"]
    P = [[[r["headcount"], r["people_cost_inr"], r["other_direct_cost_inr"]] for r in pnl if r["vertical_id"] == v[0]] for v in V]
    S = [[int(r["submitted_on"][8:10]) for r in subs if r["vertical_id"] == v[0]] for v in V]
    json.dump(dict(V=[[v[0], v[1], v[2]] for v in V], CL=CL, L=LJ, T=T, P=P, S=S), open(JSON_OUT, "w"), separators=(",", ":"))

print({n: len(r) for n, r in [("lines", lines), ("actuals", [1 for l in lines for i in range(ACT) if l["act"][i]]), ("targets", targets),
                              ("snapshots", snaps), ("submissions", subs), ("invoices", invoices), ("pnl", pnl)]})
