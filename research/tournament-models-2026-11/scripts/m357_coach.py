import os, json, glob, numpy as np
ROOT = r"C:\Users\crtra\Downloads\basketball"
import m355_r32 as B
from m354_load import ridge_b, predict, auc, kk
C = json.load(open(os.path.join(ROOT, "data", "sports_reference", "coaches", "coaches.json")))
SLUG = {}
for p in glob.glob(os.path.join(ROOT, "data", "seasons", "*", "*", "*", "roster_*.json")):
    try: j = json.load(open(p, encoding="utf-8"))
    except Exception: continue
    if j.get("school") and j.get("team"): SLUG[kk(j["team"])] = j["school"]
    SLUG.setdefault(kk(os.path.basename(os.path.dirname(p))), j.get("school"))
miss = set()
for (s, t), d in B.TEAM.items():
    y = str(int(s[:4]) + 1); sl = SLUG.get(t); e = C.get(y, {}).get(sl) if sl else None
    if not e: miss.add((s, t, sl)); e = {}
    d["coach car_s16"] = e.get("s16_before", np.nan); d["coach rec5_s16"] = e.get("s16_last5", np.nan); d["coach car_ncaa"] = e.get("ncaa_before", np.nan)
print("teams", len(B.TEAM), "missing coach", len(miss), sorted(miss)[:20])
for s, t in [("2009-10", "Butler"), ("2025-26", "Duke"), ("2013-14", "Kentucky")]:
    sl = SLUG.get(t); print(s, t, sl, C[str(int(s[:4]) + 1)][sl]["name"], B.TEAM[(s, t)]["coach car_s16"], B.TEAM[(s, t)]["coach rec5_s16"])
def run(extra, lab):
    X = np.column_stack([B.X32] + [np.array([B.raw(r["h"], r["l"], c) for r in B.REAL]) for c in extra]); y = B.y32; ph = np.zeros(len(y))
    for s in sorted(set(B.s32)):
        tr, te = B.s32 != s, B.s32 == s; b, mu, sd = ridge_b(X[tr], y[tr], B.w32[tr], 10.0); ph[te] = predict(b, mu, sd, X[te])
    print(f"{lab:40} held out AUC {auc(ph, y):.3f} right@45 {int(((ph >= .45) == (y == 1)).sum())}/{len(y)}")
    return X
run([], "20 inputs (no coach)")
X22 = run(["L coach car_s16", "L-H coach rec5_s16"], "22 inputs (coach rebuilt)")
np.save("m357_X22.npy", X22)
