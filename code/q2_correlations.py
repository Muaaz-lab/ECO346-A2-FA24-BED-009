"""
Question 2 - How the indicators move together, and where my countries break
the pattern.
Figure 2a: clustered heatmap of Spearman rank correlations (137 countries).
Figure 2b: small multiples of the six goalpost scores for my six countries.

Run:  python code/q2_correlations.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform

LABELS = {
    "ln_gdp": "Income",
    "life_exp": "Life exp.",
    "u5mr": "U5 mortality",
    "ter_gross": "Tertiary",
    "internet": "Internet",
    "lfp_female": "Female LFP",
    "fertility": "Fertility",
    "urban": "Urban",
}

# ---------------------------------------------------------------- data
# Accessing functions directly from global workspace instead of 'import utils as u'
cs = load_wdi_cross_section()
scores = score_frame(cs)
idx = build_indices(scores)
idx["rank_I1"] = idx["I1"].rank(ascending=False, method="min").astype(int)
idx["iso3"] = cs["iso3"].to_numpy()

work = cs[["iso3", "gdppc_ppp", "life_exp", "u5mr", "ter_gross",
           "internet", "lfp_female", "fertility", "urban"]].copy()
work["ln_gdp"] = np.log(work["gdppc_ppp"])
work = work.drop(columns="gdppc_ppp")

order_vars = ["ln_gdp", "life_exp", "u5mr", "ter_gross", "internet",
              "lfp_female", "fertility", "urban"]
rho = work[order_vars].corr(method="spearman")
print(f"Spearman correlations on {len(work)} countries")

# ---------------------------------------------------------------- ordering
# The seven indicators that hang together are clustered on the distance
# 1 - rho (average linkage) so that positively correlated indicators end up
# next to each other.  Female participation is uncorrelated with all of them,
# so no ordering can place it "next to" anything; it is put last, where the
# eye reads it as a detached row and column.
LONE = "lfp_female"
cluster_vars = [v for v in order_vars if v != LONE]

dist = squareform((1.0 - rho.loc[cluster_vars, cluster_vars].to_numpy()) / 2.0,
                  checks=False)
tree = linkage(dist, method="average")
ordered = [cluster_vars[i] for i in leaves_list(tree)] + [LONE]
rho_ord = rho.loc[ordered, ordered]
print("\nclustered order:", ordered)

# how strongly each indicator is tied to the rest (mean |rho| off-diagonal)
off = rho.where(~np.eye(len(rho), dtype=bool))
strength = off.abs().mean().sort_values()
strength.round(3).to_csv(OUT_DIR / "q2_mean_abs_rho.csv")
rho.round(4).to_csv(OUT_DIR / "q2_spearman_matrix.csv")
print("\nmean |rho| with the other seven:\n" + strength.round(3).to_string())

# ---------------------------------------------------------------- figure 2a
fig, ax = plt.subplots(figsize=(6.6, 5.8))
im = ax.imshow(rho_ord.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)

n = len(ordered)
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.set_xticklabels([LABELS[v] for v in ordered], fontsize=7.6, rotation=40, ha="right")
ax.set_yticklabels([LABELS[v] for v in ordered], fontsize=8)
ax.tick_params(length=0)

# value labels, in ink chosen for contrast against the cell colour
for i in range(n):
    for j in range(n):
        v = rho_ord.iloc[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.2,
                color="white" if abs(v) > 0.66 else PALETTE["ink"])

# frame the strong positive block and the female-participation outlier
ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.6)
ax.grid(which="major", visible=False)
ax.tick_params(which="minor", length=0)

cbar = fig.colorbar(im, ax=ax, fraction=0.043, pad=0.03)
cbar.set_label("Spearman rank correlation", fontsize=8.5)
cbar.ax.tick_params(labelsize=8, length=2)
cbar.outline.set_visible(False)

ax.set_title("Seven indicators rise and fall together; female participation stands apart",
             fontsize=11.5, pad=44)
ax.text(0, 1.022, "Spearman rank correlations, 137 countries, latest WDI year 2019\u20132024.\n"
                  "The seven are ordered by hierarchical clustering; female participation, "
                  "uncorrelated with all of them, is placed last.",
        transform=ax.transAxes, fontsize=7.8, color=PALETTE["muted"], va="bottom",
        linespacing=1.5)

save(fig, "fig2a_correlation_heatmap")

# ---------------------------------------------------------------- figure 2b
six_rank = idx[idx["iso3"].isin(SIX)].set_index("iso3").sort_values("rank_I1")
panel_order = list(six_rank.index)
print("\npanel order (by I1 rank):", panel_order)

all_profiles = idx[SCORES].to_numpy()
fig, axes = plt.subplots(2, 3, figsize=(9.4, 5.6), sharey=True, sharex=True)
xs = np.arange(len(SCORES))

for ax, iso in zip(axes.ravel(), panel_order):
    # all 137 countries as a pale reference cloud
    for row in all_profiles:
        ax.plot(xs, row, color=PALETTE["grey"], lw=0.35, alpha=0.18, zorder=1)

    vals = idx.loc[idx["iso3"] == iso, SCORES].to_numpy().ravel()
    ax.plot(xs, vals, color=COLORS[iso], lw=2.4, marker="o", ms=6,
            markeredgecolor="white", markeredgewidth=1.1, zorder=3)

    # value labels, kept off the edge of the panel
    for xi, v in zip(xs, vals):
        ha, dx = "center", 0
        if xi == 0:
            ha, dx = "left", 3
        elif xi == xs[-1]:
            ha, dx = "right", -6
        ax.annotate(f"{v:.2f}", xy=(xi, v), xytext=(dx, 10), textcoords="offset points",
                    ha=ha, fontsize=6.9, color=COLORS[iso], zorder=5,
                    bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.85))

    rank = int(six_rank.loc[iso, "rank_I1"])
    ax.set_title(f"{NAMES[iso]}   (I1 rank {rank})", fontsize=10.5,
                 color=COLORS[iso] if iso == FOCUS else PALETTE["ink"])
    ax.set_xlim(-0.5, len(SCORES) - 0.5)
    ax.set_ylim(0, 1.06)
    ax.set_xticks(xs)
    ax.set_xticklabels([SCORE_LABELS[s] for s in SCORES], fontsize=7.4)
    tidy_axes(ax, grid_axis="y")

for ax in axes[:, 0]:
    ax.set_ylabel("Goalpost score (0\u20131)")
for ax in axes[-1, :]:
    ax.tick_params(axis="x", length=0, pad=3)

fig.suptitle("Profiles on the six goalpost scores, against all 137 countries",
             fontsize=12.5, x=0.012, ha="left", y=1.02, fontweight="bold")
fig.text(0.012, 0.975, "Grey lines are every country in the cross-section; the coloured line is "
                       "the named country. Panels ordered by rank on I1.",
         fontsize=8.4, color=PALETTE["muted"], ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.955))

save(fig, "fig2b_country_profiles")
