import os, re, glob, json, numpy as np
ROOT = r"C:\Users\crtra\Downloads\basketball"
from m354_load import F, rows, kk
PLAY = ["Rim Attack", "Drive & Kick", "Dribble Jumper", "Mid-Range", "Perimeter Cut", "Big Cut & Roll", "Post-Up", "Inside Out", "Pick & Pop", "High-Low", "Rebound Scores", "Transition"]
def play_types(code):
    out = {}
    for f in glob.glob(os.path.join(ROOT, "dashboard", code, "shots", "*.js")):
        txt = open(f, encoding="utf-8").read(); m = re.match(r'SHOTS\[(".*?")\] = (.*);\s*$', txt, re.S)
        if not m: continue
        team = json.loads(m.group(1)); d = json.loads(m.group(2)); rr = (d.get("fives") or {}).get("rows") or []
        if not rr: continue
        o = np.sum([r[1] for r in rr], 0); dd = np.sum([r[2] for r in rr], 0); tot_o = sum(o[0::2]) or 1; tot_d = sum(dd[0::2]) or 1; r = {}
        for i, nm in enumerate(PLAY):
            r[f"pt_share {nm}"] = o[2 * i] / tot_o; r[f"pt_ppp {nm}"] = o[2 * i + 1] / max(o[2 * i], 1)
            r[f"pt_d_share {nm}"] = dd[2 * i] / tot_d; r[f"pt_d_ppp {nm}"] = dd[2 * i + 1] / max(dd[2 * i], 1)
        out[kk(team)] = r
    return out
PT = play_types("2021")
print("teams with play types 2021:", len(PT), "| Oregon in:", "Oregon" in PT)
def pct(key, t):
    arr = np.sort([v[key] for v in PT.values()]); return float(np.searchsorted(arr, PT[t][key], side="right") / len(arr))
# validate against the saved Round 1 values for 2021 teams
idx = [(j, sd) for j, r in enumerate(rows) if r["s"] == "2020-21" for sd in "HL"]
for key in ["pt_ppp Inside Out", "pt_d_ppp Transition", "pt_share Mid-Range", "pt_share Post-Up", "pt_ppp Pick & Pop", "pt_d_ppp Rim Attack", "pt_share Pick & Pop", "pt_ppp Perimeter Cut", "pt_share Perimeter Cut", "pt_ppp Rim Attack"]:
    a = [F[f"{sd} {key}"][j] for j, sd in idx if kk(rows[j][sd]) in PT]; b = [pct(key, kk(rows[j][sd])) for j, sd in idx if kk(rows[j][sd]) in PT]
    print(f"{key:24} n={len(a)} max abs diff {np.max(np.abs(np.array(a) - np.array(b))):.4f}  Oregon {pct(key, 'Oregon'):.3f}")
# ---- star usage rate: player layer from the pre-game inputs, percentile among that season's tournament team-games
t = open(os.path.join(ROOT, "dashboard", "tourneyreport.js"), encoding="utf-8").read(); T = json.loads(t[t.index("{"):t.rstrip().rstrip(";").rindex("}") + 1])
def star_usage(players):
    P = np.array(players, float); g, mins = P[:, 0], P[:, 1]; za = P[:, 3:8]; fta, to = P[:, 13], P[:, 17]
    team_min = mins.sum() or 1; fga = za.sum(1); use = fga + 0.44 * fta + to; team_use = use.sum() or 1
    usage = (use / np.maximum(mins, 1)) / (team_use / team_min); mpg = mins / np.maximum(g, 1)
    return float(usage[int(np.argmax(np.where(mpg >= 15, use / team_use, -1)))])
SU = {}
for gi, e in enumerate(T["inputs"]["live"]):
    g = T["games"][gi]
    for nm, blk in ((kk(g[3]), e[1]), (kk(g[4]), e[2])): SU.setdefault(g[0], []).append((g[2], nm, star_usage(blk[1])))
for lab, keep in (("all games", lambda r: True), ("no First Four", lambda r: r != "First Four")):
    pool = np.array([v for r, nm, v in SU["2020-21"] if keep(r)])
    a, b = [], []
    for j, r in enumerate(rows):
        if r["s"] != "2020-21": continue
        for sd in "HL":
            v = next(v for rr, nm, v in SU["2020-21"] if nm == kk(r[sd]) and rr == "First round"); a.append(F[f"{sd} star_usage_rate"][j]); b.append(float((pool <= v).mean()))
    ov = next(v for rr, nm, v in SU["2020-21"] if nm == "Oregon" and rr == "Second round")
    print(f"star usage ({lab}): max abs diff {np.max(np.abs(np.array(a) - np.array(b))):.4f} | Oregon {float((pool <= ov).mean()):.3f}")
# ---- big-man height: minutes-weighted height of F/C players from roster_2021.json, national percentile
def big_ht(p):
    try: R = json.load(open(p, encoding="utf-8"))["players"]
    except Exception: return None
    bigs = [x for x in R if (x.get("pos") or "").startswith(("F", "C"))]
    return sum((x.get("height_in") or 80) * (x.get("minutes") or 0) for x in bigs) / (sum(x.get("minutes") or 0 for x in bigs) or 1)
BH = {}
for p in glob.glob(os.path.join(ROOT, "data", "seasons", "2021", "*", "*", "roster_2021.json")):
    v = big_ht(p)
    if v is not None: BH[kk(os.path.basename(os.path.dirname(p)))] = v
vals = np.array(list(BH.values()))
a, b = [], []
for j, r in enumerate(rows):
    if r["s"] != "2020-21": continue
    for sd in "HL":
        if kk(r[sd]) in BH: a.append(F[f"{sd} big_height"][j]); b.append(float((vals <= BH[kk(r[sd])]).mean()))
print(f"big height: teams {len(BH)} n={len(a)} max abs diff {np.max(np.abs(np.array(a) - np.array(b))):.4f} | Oregon {float((vals <= BH['Oregon']).mean()):.3f}")
tx = open(os.path.join(ROOT, "dashboard", "dashboard_2021.html"), encoding="utf-8").read(); DD = json.JSONDecoder().raw_decode(tx[tx.index('{"meta"'):])[0]
GM = {kk(x["name"]): x["w"] + x["l"] for x in DD["teams"]}
print("page teams", len(GM), "roster teams not on page", [t for t in BH if t not in GM][:5])
for mn in (0, 8, 10):
    vals = np.array([v for t, v in BH.items() if GM.get(t, 0) >= mn]); a, b = [], []
    for j, r in enumerate(rows):
        if r["s"] != "2020-21": continue
        for sd in "HL":
            if kk(r[sd]) in BH: a.append(F[f"{sd} big_height"][j]); b.append(float((vals <= BH[kk(r[sd])]).mean()))
    d = np.array(a) - np.array(b); print(f"  pool >= {mn} games ({len(vals)}): max abs diff {np.abs(d).max():.4f}, mean {d.mean():+.4f}, rank corr {np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(b)))[0,1]:.4f} | Oregon {float((vals <= BH['Oregon']).mean()):.3f}")
TW = {}
for g in T["games"]:
    if g[2] == "First Four": continue
    w = g[3] if g[8] > 0 else g[4]
    TW[(g[0], kk(w))] = TW.get((g[0], kk(w)), 0) + 1
SEAS = sorted({g[0] for g in T["games"]})
tw3 = lambda s, t: sum(TW.get((p, t), 0) for p in SEAS[max(0, SEAS.index(s) - 3):SEAS.index(s)])
a = [F[f"{sd} tourney wins last 3"][j] for j, r in enumerate(rows) for sd in "HL"]; b = [tw3(r["s"], kk(r[sd])) for j, r in enumerate(rows) for sd in "HL"]
print("tourney wins last 3: mismatches", sum(x != y for x, y in zip(a, b)), "of", len(a), "| Oregon 2021:", tw3("2020-21", "Oregon"))
ORE = {k_: pct(k_, "Oregon") for k_ in PT["Oregon"]}
pool = np.array([v for r, nm, v in SU["2020-21"]]); ORE["star_usage_rate"] = float((pool <= next(v for rr, nm, v in SU["2020-21"] if nm == "Oregon" and rr == "Second round")).mean())
ORE["big_height"] = float((np.array(list(BH.values())) <= BH["Oregon"]).mean()); ORE["tourney wins last 3"] = float(tw3("2020-21", "Oregon")); ORE["seed"] = 7
json.dump(ORE, open("m359_oregon.json", "w"), indent=0); print("saved Oregon", len(ORE))
