import os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = r"C:\Users\crtra\Downloads\basketball"
kk = lambda s: (s or "").rstrip(". ")
D = json.load(open(os.path.join(H, "m186_r64_features.json"))); F = {k: np.array(v, float) for k, v in D["F"].items()}; rows = D["rows"]; y = np.array(D["y"])
t = open(os.path.join(ROOT, "dashboard", "tourneyreport.js"), encoding="utf-8").read()
T = json.loads(t[t.index("{"):t.rstrip().rstrip(";").rindex("}") + 1]); PL = {}
for gi, e in enumerate(T["inputs"]["live"]):
    g = T["games"][gi]
    for nm, blk in ((kk(g[3]), e[1]), (kk(g[4]), e[2])): PL[(g[0], nm, kk(g[4]) if nm == kk(g[3]) else kk(g[3]))] = np.array(blk[1], float)
def cast(P):
    g_, mins, bpm = P[:, 0], P[:, 1], P[:, 2]; mpg = mins / np.maximum(g_, 1); rot = np.where(mpg >= 10)[0]
    if len(rot) < 3: return np.nan
    top = rot[np.argsort(-bpm[rot])[:2]]; rest = np.setdiff1d(rot, top)
    return float(np.average(bpm[rest], weights=mins[rest])) if len(rest) else np.nan
for side, oth in (("H", "L"), ("L", "H")):
    v = np.array([cast(PL[(r["s"], kk(r[side]), kk(r[oth]))]) if (r["s"], kk(r[side]), kk(r[oth])) in PL else np.nan for r in rows])
    print(side, "cast missing", int(np.isnan(v).sum())); v[np.isnan(v)] = np.nanmean(v); F[f"{side} cast_bpm_bpm"] = v
def col(name):
    lab, k = name.split(" ", 1); return F["L " + k] - F["H " + k] if lab == "L-H" else F[lab + " " + k]
IN64 = json.load(open(os.path.join(H, "upset_model_r64.json")))["inputs"]
X64 = np.column_stack([col(c) for c in IN64]); y64 = y; s64 = np.array([r["s"] for r in rows])
w64 = 0.5 ** ((2026 - np.array([int(s[:4]) + 1 for s in s64])) / 12)
def ridge_b(X, y, w, lam):
    mu, sd = X.mean(0), X.std(0) + 1e-9; A = np.column_stack([(X - mu) / sd, np.ones(len(X))]); b = np.zeros(A.shape[1]); P = lam * np.eye(A.shape[1]); P[-1, -1] = 0
    for _ in range(60):
        p = 1 / (1 + np.exp(-A @ b)); Hm = A.T @ (A * (w * p * (1 - p))[:, None]) + P; b += np.linalg.solve(Hm, A.T @ (w * (y - p)) - P @ b)
    return b, mu, sd
def auc(s, yy):
    o = np.argsort(s, kind="mergesort"); r = np.empty(len(s)); r[o] = np.arange(1, len(s) + 1); n1 = yy.sum(); return (r[yy == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(yy) - n1))
def predict(b, mu, sd, X): return 1 / (1 + np.exp(-(np.column_stack([(X - mu) / sd, np.ones(len(X))]) @ b)))
if __name__ == "__main__":
    b, mu, sd = ridge_b(X64, y64, w64, 30.0); p = predict(b, mu, sd, X64)
    print("R64", X64.shape, "fit all: right @40", int(((p >= .4) == (y64 == 1)).sum()), "AUC %.3f" % auc(p, y64))
    O = np.array(json.load(open(os.path.join(H, "m230_out.json")))["p_all"]); print("corr with saved p_all %.4f" % np.corrcoef(O, p)[0, 1])
