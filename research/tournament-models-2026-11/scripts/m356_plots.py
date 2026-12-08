import os, sys, re, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import m354_load as A, m355_r32 as B
B.X32 = np.load("m357_X22.npy"); B.IN32 = B.IN32 + ["L coach car_s16", "L-H coach rec5_s16"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BLUE, ORANGE, GRAY, INK, MUTED = "#2f6db5", "#d9822b", "#9aa3ad", "#1f2328", "#5b636b"
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.edgecolor": "#c9ced4", "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#eceff2", "grid.linewidth": .8, "axes.axisbelow": True})
PT = {"pt_ppp": "pts/play on", "pt_d_ppp": "pts/play allowed on", "pt_share": "share of plays:", "pt_d_share": "share of plays allowed:"}
WORD = {"d_blk": "block rate (D)", "pm_close2h": "2nd-half margin, close games", "star_usage_rate": "star usage gap vs teammates", "3pt/vol: mar_sd": "3PT volatility (margin SD)",
        "basic: ppg": "points per game", "returning": "returning minutes", "big_height": "big-man height", "ftr": "free-throw rate", "tourney wins last 3": "program tourney wins, last 3 yrs",
        "depth_bpm": "depth (bench BPM)", "d_tov": "turnovers forced", "orb": "off. rebound rate", "cast_bpm_bpm": "supporting-cast BPM", "exp": "experience", "coach car_s16": "coach career Sweet 16s", "coach rec5_s16": "coach Sweet 16s, last 5 yrs", "bench_minutes": "bench minutes"}
SIDE = {"H": "Fav:", "L": "Dog:", "L-H": "Gap (dog-fav):"}
def nice(c):
    if c.startswith("MU "): return "Matchup: " + c[3:]
    side, b = c.split(" ", 1); m = re.match(r"(pt_d_ppp|pt_ppp|pt_d_share|pt_share) (.+)", b)
    return f"{SIDE[side]} " + (f"{PT[m.group(1)]} {m.group(2)}" if m else WORD.get(b, b))
def importance(X, y, w, lam, names, title, fn, seed=0):
    b, mu, sd = A.ridge_b(X, y, w, lam); coef = b[:-1]; base = A.auc(A.predict(b, mu, sd, X), y); rng = np.random.default_rng(seed); drop = []
    for j in range(X.shape[1]):
        d = []
        for _ in range(40):
            Xp = X.copy(); Xp[:, j] = rng.permutation(Xp[:, j]); d.append(base - A.auc(A.predict(b, mu, sd, Xp), y))
        drop.append(np.mean(d))
    drop = np.array(drop); o = np.argsort(np.abs(coef)); lab = [nice(names[i]) for i in o]
    fig, ax = plt.subplots(1, 2, figsize=(14, .34 * len(names) + 1.6), sharey=True)
    col = [ORANGE if coef[i] > 0 else BLUE for i in o]
    ax[0].barh(range(len(o)), coef[o], color=col, height=.68); ax[0].axvline(0, color=MUTED, lw=1)
    ax[0].set_yticks(range(len(o))); ax[0].set_yticklabels(lab); ax[0].set_xlabel("weight per 1 SD of the input (log-odds)")
    ax[0].set_title("Model weights (inputs standardized)", loc="left", color=INK, fontsize=11)
    ax[1].barh(range(len(o)), drop[o] * 100, color=col, height=.68); ax[1].axvline(0, color=MUTED, lw=1)
    ax[1].set_xlabel("AUC lost when the input is shuffled (points x100)"); ax[1].set_title("Permutation importance", loc="left", color=INK, fontsize=11)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=ORANGE, label="higher -> upset more likely"), Patch(color=BLUE, label="higher -> favorite more likely")], loc="upper right", ncol=2, frameon=False)
    fig.suptitle(title, x=.01, ha="left", fontsize=13, color=INK, fontweight="bold"); fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig(os.path.join(OUT, fn), dpi=150); plt.close(fig)
    return coef, drop, base
def pca(X, y, names, title, fn, prob):
    Z = (X - X.mean(0)) / (X.std(0) + 1e-9); U, S, Vt = np.linalg.svd(Z, full_matrices=False); pve = S ** 2 / (S ** 2).sum(); PC = Z @ Vt.T
    r_up = np.array([np.corrcoef(PC[:, k], y)[0, 1] for k in range(len(S))])
    fig = plt.figure(figsize=(15, 10)); gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
    ax = fig.add_subplot(gs[0, 0]); up = y == 1
    ax.scatter(PC[~up, 0], PC[~up, 1], s=16, color=BLUE, alpha=.55, label=f"favorite won ({int((~up).sum())})", edgecolors="white", linewidths=.4)
    ax.scatter(PC[up, 0], PC[up, 1], s=22, color=ORANGE, alpha=.85, label=f"upset ({int(up.sum())})", edgecolors="white", linewidths=.4)
    sc = 2.6 * np.abs(PC[:, :2]).max() / 3
    top = np.argsort(-(Vt[0] ** 2 + Vt[1] ** 2))[:6]
    for k in top:
        ax.annotate("", xy=(Vt[0, k] * sc, Vt[1, k] * sc), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=INK, lw=1))
        nb = list(top).index(k) + 1; ax.text(Vt[0, k] * sc * 1.08, Vt[1, k] * sc * 1.08, str(nb), fontsize=9, color=INK, fontweight="bold", ha="center", va="center",
                                              bbox=dict(boxstyle="circle,pad=.15", fc="white", ec=INK, lw=.6))
    ax.text(.99, .99, chr(10).join(f"{i + 1}  {nice(names[k])}" for i, k in enumerate(top)), transform=ax.transAxes, ha="right", va="top", fontsize=7.5, color=INK,
            bbox=dict(fc="white", ec="#c9ced4", alpha=.92))
    ax.set_xlabel(f"PC1 ({pve[0]:.0%} of variance, r with upset {r_up[0]:+.2f})"); ax.set_ylabel(f"PC2 ({pve[1]:.0%}, r {r_up[1]:+.2f})")
    ax.set_title("Games on the first two components (arrows: 6 biggest loadings)", loc="left", fontsize=11, color=INK); ax.legend(frameon=False, loc="lower left")
    ax2 = fig.add_subplot(gs[0, 1]); kk_ = np.arange(1, len(S) + 1)
    ax2.bar(kk_, pve * 100, color=GRAY, width=.7, label="variance explained (%)")
    ax2.plot(kk_, np.abs(r_up) * 100, "o-", color=ORANGE, ms=4, lw=1.5, label="|correlation with upset| x100")
    n80 = int(np.searchsorted(np.cumsum(pve), .8) + 1)
    ax2.set_xlabel("component"); ax2.set_title(f"Scree: {n80} of {len(S)} components hold 80% of the variance", loc="left", fontsize=11, color=INK); ax2.legend(frameon=False)
    ax3 = fig.add_subplot(gs[1, :]); K = 4; L = Vt[:K].T
    o = np.argsort(-np.abs(L[:, 0])); im = ax3.imshow(L[o].T, aspect="auto", cmap="RdBu_r", vmin=-.6, vmax=.6)
    ax3.set_yticks(range(K)); ax3.set_yticklabels([f"PC{k + 1} ({pve[k]:.0%})" for k in range(K)]); ax3.set_xticks(range(len(o))); ax3.set_xticklabels([nice(names[i]) for i in o], rotation=60, ha="right", fontsize=7.5)
    ax3.grid(False); fig.colorbar(im, ax=ax3, fraction=.02, pad=.01, label="loading")
    ax3.set_title("Loadings, first 4 components (red = rises with the component, blue = falls)", loc="left", fontsize=11, color=INK)
    fig.suptitle(title, x=.01, ha="left", fontsize=13, color=INK, fontweight="bold"); fig.tight_layout(rect=(0, 0, 1, .96)); fig.savefig(os.path.join(OUT, fn), dpi=150); plt.close(fig)
    return pve, r_up, Vt, n80
if __name__ == "__main__":
    res = {}
    for key, X, y, w, lam, names, lab in (("r64", A.X64, A.y64, A.w64, 30.0, A.IN64, "Round of 64 Upset Model (31 inputs, 511 games 2010-2026)"),
                                          ("r32", B.X32, B.y32, B.w32, 10.0, B.IN32, "Round of 32 Upset Model (22 inputs, 256 games 2010-2026)")):
        coef, drop, base = importance(X, y, w, lam, names, lab + " - variable importance", f"{key}_importance.png")
        pve, r_up, Vt, n80 = pca(X, y, names, lab + " - PCA of its inputs", f"{key}_pca.png", None)
        o = np.argsort(-np.abs(coef))
        print(f"\n== {key}: fit-all AUC {base:.3f}; PCs for 80%: {n80}/{len(names)}; PC1 {pve[0]:.1%} PC2 {pve[1]:.1%}")
        print("  top weights:", [(nice(names[i]), round(float(coef[i]), 2), round(float(drop[i] * 100), 1)) for i in o[:8]])
        print("  PCs most tied to upsets:", [(k + 1, round(float(r_up[k]), 2), f"{pve[k]:.0%}") for k in np.argsort(-np.abs(r_up))[:4]])
        for k in range(2): print(f"  PC{k + 1} top:", [(nice(names[i]), round(float(Vt[k, i]), 2)) for i in np.argsort(-np.abs(Vt[k]))[:5]])
        res[key] = {"inputs": names, "weights": coef.tolist(), "perm_auc_drop": drop.tolist(), "pve": pve.tolist(), "r_upset": r_up.tolist()}
    json.dump(res, open(os.path.join(OUT, "pca_importance.json"), "w"), indent=1)
