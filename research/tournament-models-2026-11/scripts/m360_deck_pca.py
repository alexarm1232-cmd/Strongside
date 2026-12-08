import numpy as np, matplotlib, json
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import m354_load as A, m355_r32 as B
from m356_plots import nice
NAVY, RUST, MUTED, BG, GRID = "#15233B", "#B04A17", "#4A5568", "#F5F2EA", "#DCD5C6"
plt.rcParams.update({"font.family": "Arial", "font.size": 15, "text.color": NAVY, "axes.labelcolor": NAVY, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#E9E2D2", "axes.axisbelow": True, "figure.facecolor": BG, "axes.facecolor": BG})
out = {}
for key, X, y, names in (("r64", A.X64, A.y64, A.IN64), ("r32", B.X32, B.y32, B.IN32)):
    Z = (X - X.mean(0)) / (X.std(0) + 1e-9); U, S, Vt = np.linalg.svd(Z, full_matrices=False); pve = S ** 2 / (S ** 2).sum(); PC = Z @ Vt.T
    r = np.array([np.corrcoef(PC[:, k], y)[0, 1] for k in range(len(S))])
    # orient PC1 and PC2 so that + = more upsets (sign of a component is arbitrary)
    for k in range(2):
        if r[k] < 0: PC[:, k] *= -1; Vt[k] *= -1; r[k] *= -1
    fig, ax = plt.subplots(1, 2, figsize=(16.64, 6.0), dpi=150, gridspec_kw={"width_ratios": [1.25, 1]})
    up = y == 1
    ax[0].scatter(PC[~up, 0], PC[~up, 1], s=26, color=NAVY, alpha=.35, edgecolors="none", label=f"Favorite won ({int((~up).sum())})")
    ax[0].scatter(PC[up, 0], PC[up, 1], s=34, color=RUST, alpha=.9, edgecolors=BG, linewidths=.5, label=f"Upset ({int(up.sum())})")
    ax[0].set_xlabel(f"PC1 · {pve[0]:.0%} of the spread · r with upset {r[0]:+.2f}"); ax[0].set_ylabel(f"PC2 · {pve[1]:.0%} · r {r[1]:+.2f}")
    ax[0].legend(frameon=False, loc="upper left", fontsize=14)
    kk = np.arange(1, len(S) + 1)
    ax[1].bar(kk, pve * 100, color="#C9C0AE", width=.72, label="Share of the spread (%)")
    ax[1].plot(kk, np.abs(r) * 100, "o-", color=RUST, ms=5, lw=2, label="Tie to upsets, |r| × 100")
    ax[1].set_xlabel("Component"); ax[1].legend(frameon=False, fontsize=14)
    fig.tight_layout(); fig.savefig(f"deckimg/{key}_pca_deck.png", facecolor=BG); plt.close(fig)
    n80 = int(np.searchsorted(np.cumsum(pve), .8) + 1)
    top = lambda k: [(nice(names[i]), round(float(Vt[k, i]), 2)) for i in np.argsort(-np.abs(Vt[k]))[:4]]
    out[key] = dict(n=len(names), n80=n80, pve=[round(float(v), 3) for v in pve[:3]], r=[round(float(v), 2) for v in r[:3]], pc1=top(0), pc2=top(1),
                    best=[(int(k + 1), round(float(abs(r[k])), 2)) for k in np.argsort(-np.abs(r))[:3]])
print(json.dumps(out, indent=1))
