# PCA and variable importance: Round of 64 and Round of 32 Upset Models

Charts (fit on all years, inputs standardized, the models' own ridge and season weights):
- `r64_importance.png`, `r32_importance.png`: each input's weight (log-odds per 1 SD), and how much AUC drops when that
  input is shuffled (permutation importance, 40 shuffles). Orange = a higher value makes the upset more likely, blue = the favorite.
- `r64_pca.png`, `r32_pca.png`: PCA of each model's inputs: games on the first two components (orange = upset),
  scree with each component's correlation with the upset, and the loadings of the first four components.
- `pca_importance.json`: the numbers behind the charts.

Checks: the R64 rebuild matches the locked model exactly (412/511 at 40%, AUC 0.836 fit on all years).
The R32 model (22 inputs, ridge 10) is 207/256 at 45% each year held out, AUC 0.806, against the locked 208 / 0.811:
the rebuilt coach and big-man height numbers differ slightly from the originals. 2021 Oregon (Round 1 no-contest, so no
Round 1 row) has its season measures rebuilt the same way in scripts/m359_oregon.py (play-type and big-height
percentiles, star usage from its Round of 32 pre-game inputs, program wins; all checked against the saved 2021 values),
so its Round of 32 win over Iowa is in.

The R32 model's two coach inputs (the lower seed coach's career Sweet 16s, and the gap in the coaches' Sweet 16s in the
last 5 seasons) were rebuilt on 2026-12-08 from Sports Reference's season coaches pages, 2005-2026
(`scripts/m358_build_coaches.py`, output `results/coaches_2005_2026.json`; pages saved in data/sports_reference/coaches).
Counts are as of before each season: career total minus that season's run.

Deck versions of the charts: m360_deck_pca.py, m361_deck_svg.py (slides 27-33 of the Andrew vs Our Model deck).
Scripts: m354_load.py (R64 inputs), m355_r32.py (R32 games and inputs), m357_coach.py (coach inputs), m356_plots.py (charts).
