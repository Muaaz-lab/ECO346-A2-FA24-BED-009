"""
Question 1 - Ranking the world three ways.
Builds I1, I2 and I3 for the 137-country cross-section, ranks them, and draws
Figure 1: a slopegraph of the world ranks of the six assigned countries.

Run:  python code/q1_ranking.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------- data
# Using the global functions and variables defined in the previous cell instead of 'import utils as u'
cs = load_wdi_cross_section()
scores = score_frame(cs)
df = add_ranks(build_indices(scores))
df.insert(0, "iso3", cs["iso3"].to_numpy())
df.insert(1, "country", cs["country"].to_numpy())

print(f"Cross-section: {len(df)} countries with all eight indicators")

# ---------------------------------------------------------------- numbers
six = df[df["iso3"].isin(SIX)].set_index("iso3").loc[SIX]
print("\nRanks of the six countries")
print(six[["I1", "I2", "I3", "rank_I1", "rank_I2", "rank_I3"]].round(3).to_string())

shift_formula = (df["rank_I2"] - df["rank_I1"]).abs()
shift_indics = (df["rank_I3"] - df["rank_I1"]).abs()
summary = pd.DataFrame({
    "focus_country": [NAMES[FOCUS]],
    "rank_I1": [int(six.loc[FOCUS, "rank_I1"])],
    "rank_I2": [int(six.loc[FOCUS, "rank_I2"])],
    "rank_I3": [int(six.loc[FOCUS, "rank_I3"])],
    "mean_abs_shift_formula_all137": [round(shift_formula.mean(), 2)],
    "mean_abs_shift_indicators_all137": [round(shift_indics.mean(), 2)],
    "spearman_I1_I2": [round(df["rank_I1"].corr(df["rank_I2"], method="spearman"), 3)],
    "spearman_I1_I3": [round(df["rank_I1"].corr(df["rank_I3"], method="spearman"), 3)],
    "mean_abs_shift_formula_six": [round((six["rank_I2"] - six["rank_I1"]).abs().mean(), 2)],
    "mean_abs_shift_indicators_six": [round((six["rank_I3"] - six["rank_I1"]).abs().mean(), 2)],
})
summary.to_csv(OUT_DIR / "q1_summary.csv", index=False)
df.to_csv(OUT_DIR / "q1_indices_all137.csv", index=False)
six.round(4).to_csv(OUT_DIR / "q1_six_countries.csv")
print("\n" + summary.T.to_string())

# ---------------------------------------------------------------- figure 1
cols = ["rank_I1", "rank_I2", "rank_I3"]
xlab = ["I1\narithmetic mean\nof 5 indicators",
        "I2\ngeometric mean\nof 5 indicators",
        "I3\narithmetic mean\nof 6 indicators"]

fig, ax = plt.subplots(figsize=(7.4, 5.4))
x = np.arange(3)

# reference grid: the vertical rails of the slopegraph
for xi in x:
    ax.axvline(xi, color=PALETTE["grid"], lw=1.0, zorder=1)

# every country as a very light line for context
for _, row in df.iterrows():
    ax.plot(x, row[cols].to_numpy(float), color=PALETTE["grey"],
            lw=0.35, alpha=0.30, zorder=1)

# the six countries
for iso in SIX:
    y = six.loc[iso, cols].to_numpy(float)
    is_focus = iso == FOCUS
    ax.plot(x, y, color=COLORS[iso], lw=3.0 if is_focus else 2.1,
            marker="o", ms=8 if is_focus else 6.5, zorder=4,
            markeredgecolor="white", markeredgewidth=1.3,
            alpha=1.0 if is_focus else 0.95,
            label=NAMES[iso])

# direct labels: starting rank on the left, country name and closing rank on
# the right.  Labels are nudged apart by a few ranks so that no two collide.
left_y = spread_labels(six["rank_I1"].to_numpy(float), min_gap=4.6)
for iso, yl in zip(SIX, left_y):
    is_focus = iso == FOCUS
    r1 = int(six.loc[iso, "rank_I1"])
    ax.annotate(f"{r1}", xy=(-0.02, six.loc[iso, "rank_I1"]), xytext=(-0.055, yl),
                ha="right", va="center",
                fontsize=9.5 if is_focus else 8.8,
                fontweight="bold" if is_focus else "normal",
                color=COLORS[iso], annotation_clip=False)
    if abs(yl - six.loc[iso, "rank_I1"]) > 1.2:      # leader line when nudged
        ax.plot([-0.048, -0.028], [yl, six.loc[iso, "rank_I1"]],
                color=COLORS[iso], lw=0.7, alpha=0.55, clip_on=False)

right_y = spread_labels(six["rank_I3"].to_numpy(float), min_gap=5.0)
for iso, yr in zip(SIX, right_y):
    is_focus = iso == FOCUS
    ax.annotate(f"{NAMES[iso]}  {int(six.loc[iso, 'rank_I3'])}",
                xy=(2.02, six.loc[iso, "rank_I3"]), xytext=(2.06, yr),
                ha="left", va="center",
                fontsize=10 if is_focus else 9.2,
                fontweight="bold" if is_focus else "normal",
                color=COLORS[iso], annotation_clip=False)
    if abs(yr - six.loc[iso, "rank_I3"]) > 1.2:
        ax.plot([2.03, 2.05], [six.loc[iso, "rank_I3"], yr],
                color=COLORS[iso], lw=0.7, alpha=0.55, clip_on=False)

ax.set_xlim(-0.30, 2.62)
ax.set_ylim(141, 0)
ax.set_xticks(x)
ax.set_xticklabels(xlab, fontsize=9)
ax.set_yticks([1, 20, 40, 60, 80, 100, 120, 137])
ax.set_ylabel("World rank  (1 = highest score)")
ax.set_title("Changing the formula barely moves the ranking; changing the indicators does",
             fontsize=12, pad=26)
ax.text(0, 1.035, "World rank of the six assigned countries under three composite indices, "
                  "137 countries, latest WDI year 2019\u20132024",
        transform=ax.transAxes, fontsize=9, color=PALETTE["muted"], va="bottom")
tidy_axes(ax, grid_axis="y")
ax.set_xticks(x)
ax.tick_params(axis="x", length=0, pad=6)

# note on what each move changes
ax.annotate("same five\nindicators", xy=(0.5, 136), ha="center", va="center",
            fontsize=8.2, color=PALETTE["muted"], style="italic")
ax.annotate("one extra\nindicator", xy=(1.5, 136), ha="center", va="center",
            fontsize=8.2, color=PALETTE["muted"], style="italic")

save(fig, "fig1_rank_slopegraph")
