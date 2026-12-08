import json, re, html
d = json.load(open(r"C:/Users/crtra/Downloads/basketball/research/tournament-models-2026-11/pca/pca_importance.json"))
PT = {"pt_ppp": "{t} scoring", "pt_d_ppp": "{t} defense", "pt_share": "{t} use", "pt_d_share": "{t} allowed (share)"}
WORD = {"d_blk": "blocks", "pm_close2h": "close 2nd-half margin", "star_usage_rate": "star usage", "3pt/vol: mar_sd": "margin swings", "basic: ppg": "points per game",
        "returning": "returning minutes", "big_height": "big-man height", "ftr": "free-throw rate", "tourney wins last 3": "program tourney wins (3 yrs)",
        "depth_bpm": "bench BPM", "d_tov": "turnovers forced", "orb": "offensive rebounding", "cast_bpm_bpm": "supporting-cast BPM", "exp": "experience",
        "bench_minutes": "bench minutes", "coach car_s16": "coach's career Sweet 16s", "coach rec5_s16": "coach Sweet 16s (5 yrs)"}
MU = {"Pick & Pop: lower uses x higher leaks": "Pick & Pop matchup (dog uses, fav leaks)", "Perimeter Cut: lower good at x higher leaks": "Perimeter Cut matchup (scoring)",
      "Perimeter Cut: lower uses x higher allows often": "Perimeter Cut matchup (use)"}
def name(c):
    if c.startswith("MU "):
        c = c[3:]; return MU.get(c, "Rim Attack matchup edge")
    side, b = c.split(" ", 1); m = re.match(r"(pt_d_ppp|pt_ppp|pt_d_share|pt_share) (.+)", b)
    w = PT[m.group(1)].format(t=m.group(2)) if m else WORD.get(b, b)
    out = {"H": "Favorite ", "L": "Underdog ", "L-H": ""}[side] + w + (" gap" if side == "L-H" else ""); return out[0].upper() + out[1:]
RUST, NAVY, INK, MUT = "#B04A17", "#15233B", "#15233B", "#4A5568"
def svg(key, n, label):
    D = d[key]; rows = sorted(range(len(D["inputs"])), key=lambda i: -D["perm_auc_drop"][i])[:n]
    wmax = max(abs(D["weights"][i]) for i in rows); amax = max(D["perm_auc_drop"][i] for i in rows)
    rh = 40; top = 56; H = top + rh * len(rows) + 8; f = 'font-family="Public Sans, Arial, sans-serif"'
    s = [f'<svg aria-label="{html.escape(label)}" width="1664" height="{H}" viewBox="0 0 1664 {H}">']
    s.append(f'<text x="880" y="28" text-anchor="middle" font-size="24" font-weight="700" fill="{MUT}" {f}>Weight (per 1 SD)</text>')
    s.append(f'<text x="1430" y="28" text-anchor="middle" font-size="24" font-weight="700" fill="{MUT}" {f}>AUC lost if shuffled</text>')
    s.append(f'<line x1="880" y1="{top - 8}" x2="880" y2="{H - 4}" stroke="#C9C0AE" stroke-width="2"/>')
    for j, i in enumerate(rows):
        y = top + j * rh; w = D["weights"][i]; a = D["perm_auc_drop"][i]; col = RUST if w > 0 else NAVY
        s.append(f'<text x="560" y="{y + 26}" text-anchor="end" font-size="24" fill="{INK}" {f}>{html.escape(name(D["inputs"][i]))}</text>')
        bw = abs(w) / wmax * 200; x0 = 880 if w > 0 else 880 - bw
        s.append(f'<rect x="{x0:.1f}" y="{y + 6}" width="{bw:.1f}" height="26" rx="4" fill="{col}"/>')
        tx = 880 + bw + 10 if w > 0 else 880 - bw - 10; anc = "start" if w > 0 else "end"
        s.append(f'<text x="{tx:.1f}" y="{y + 27}" text-anchor="{anc}" font-size="24" fill="{MUT}" {f}>{w:+.2f}</text>')
        aw = max(a, 0) / amax * 300
        s.append(f'<rect x="1240" y="{y + 6}" width="{aw:.1f}" height="26" rx="4" fill="{col}" opacity="0.85"/>')
        s.append(f'<text x="{1240 + aw + 10:.1f}" y="{y + 27}" font-size="24" fill="{MUT}" {f}>{a:.3f}</text>')
    s.append("</svg>"); return "".join(s), H
for key, n, lab in (("r64", 14, "Round of 64 Upset Model: the 14 inputs it leans on most, with their weights and the AUC lost when each is shuffled"),
                    ("r32", 14, "Round of 32 Upset Model: the 14 inputs it leans on most, with their weights and the AUC lost when each is shuffled")):
    sv, H = svg(key, n, lab); open(f"deckimg/{key}_w.svg", "w", encoding="utf-8").write(sv); print(key, H, len(sv))
    D = d[key]; o = sorted(range(len(D["inputs"])), key=lambda i: -D["perm_auc_drop"][i])
    print("  ", [(name(D["inputs"][i]), round(D["weights"][i], 2), round(D["perm_auc_drop"][i], 3)) for i in o[:6]])
