import os, json, numpy as np
from m354_load import F, rows, kk, ridge_b, predict, auc
H = os.path.dirname(os.path.abspath(__file__))
BASES = sorted({k[2:] for k in F if ("H " + k[2:]) in F and ("L " + k[2:]) in F})
TEAM = {}
for j, r in enumerate(rows):
    for sd in "HL":
        d = {b: float(F[f"{sd} {b}"][j]) for b in BASES}; d["seed"] = r["s" + sd]; TEAM[(r["s"], kk(r[sd]))] = d
# 2021 Oregon: its Round 1 game was a no-contest, so it has no Round 1 row; its season measures were recomputed the same
# way (m359_oregon.py: play-type and big-height percentiles, star usage from its Round of 32 pre-game inputs, program wins)
TEAM[("2020-21", "Oregon")] = json.load(open(os.path.join(H, "m359_oregon.json")))
t = open(os.path.join(H, "m242_bracket_in.js"), encoding="utf-8").read(); BI = json.loads(t[t.index("{"):t.rstrip().rstrip(";").rindex("}") + 1]); SEASONS = sorted(BI)
LOCK = ["L-H star_usage_rate", "H pt_d_share Post-Up", "L pt_ppp Inside Out", "L-H pt_ppp Pick & Pop", "H pt_ppp Big Cut & Roll",
        "L pt_d_ppp Transition", "H ftr", "H exp", "L pt_share Mid-Range", "L pt_share Post-Up", "L-H big_height", "H pt_d_ppp High-Low",
        "L-H tourney wins last 3", "H bench_minutes", "H pt_share Perimeter Cut", "L-H pt_d_ppp Rim Attack"]
def raw(h, l, c):
    side, b = c.split(" ", 1); A, Bv = TEAM[h], TEAM[l]
    return Bv[b] - A[b] if side == "L-H" else (A[b] if side == "H" else Bv[b])
REAL = []; skipped = []
for s in SEASONS:
    Wn = [kk(g["won"]) for g in BI[s]["games"]]; wins = {kk(k): v for k, v in BI[s]["wins"].items()}
    for p in range(16):
        a, b = Wn[2 * p], Wn[2 * p + 1]
        if (s, a) not in TEAM or (s, b) not in TEAM: skipped.append((s, a, b)); continue
        h, l = (a, b) if TEAM[(s, a)]["seed"] <= TEAM[(s, b)]["seed"] else (b, a)
        if TEAM[(s, h)]["seed"] == TEAM[(s, l)]["seed"]: continue
        REAL.append(dict(s=s, h=(s, h), l=(s, l), up=int(wins.get(l, 0) >= 2)))
yR = np.array([r["up"] for r in REAL]); sR = np.array([r["s"] for r in REAL]); nR = len(REAL)
PTM = [("Pick & Pop: lower uses x higher leaks", "L pt_share Pick & Pop", "H pt_d_ppp Pick & Pop"), ("Perimeter Cut: lower good at x higher leaks", "L pt_ppp Perimeter Cut", "H pt_d_ppp Perimeter Cut"),
       ("Perimeter Cut: lower uses x higher allows often", "L pt_share Perimeter Cut", "H pt_d_share Perimeter Cut")]
STD = {}
for c in [c for _, a, b in PTM for c in (a, b)] + ["L pt_ppp Rim Attack", "H pt_d_ppp Rim Attack", "H pt_ppp Rim Attack", "L pt_d_ppp Rim Attack"]:
    v = np.array([raw(r["h"], r["l"], c) for r in REAL]); STD[c] = (v.mean(), v.std() + 1e-12)
zz = lambda h, l, c: (raw(h, l, c) - STD[c][0]) / STD[c][1]
def feats(h, l):
    v = [raw(h, l, c) for c in LOCK] + [zz(h, l, a) * zz(h, l, b) for _, a, b in PTM]
    v += [(zz(h, l, "L pt_ppp Rim Attack") + zz(h, l, "H pt_d_ppp Rim Attack")) - (zz(h, l, "H pt_ppp Rim Attack") + zz(h, l, "L pt_d_ppp Rim Attack"))]
    return v
IN32 = LOCK + ["MU " + m for m, _, _ in PTM] + ["MU Rim Attack edge (lower's attack + higher's leak - reverse)"]
X32 = np.array([feats(r["h"], r["l"]) for r in REAL]); w32 = 0.5 ** ((2026 - np.array([int(s[:4]) + 1 for s in sR])) / 12); y32 = yR; s32 = sR
if __name__ == "__main__":
    print("skipped", skipped); print("R32 games", nR, "upsets", int(yR.sum()), X32.shape)
    ph = np.zeros(nR)
    for s in SEASONS:
        tr, te = s32 != s, s32 == s
        if te.any(): b, mu, sd = ridge_b(X32[tr], y32[tr], w32[tr], 10.0); ph[te] = predict(b, mu, sd, X32[te])
    b, mu, sd = ridge_b(X32, y32, w32, 10.0); pa = predict(b, mu, sd, X32)
    print("held out: AUC %.3f right@45 %d | fit all AUC %.3f right@45 %d | higher seed %d" % (auc(ph, y32), ((ph >= .45) == (y32 == 1)).sum(), auc(pa, y32), ((pa >= .45) == (y32 == 1)).sum(), (y32 == 0).sum()))
