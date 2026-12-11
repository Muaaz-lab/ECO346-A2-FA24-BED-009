"""
Question 4 - My countries among the world's trajectories.
Figure 4a: all 141 countries, log GDP per capita, my six highlighted.
Figure 4b: event time around each country's doubling year.
Figure 4c: sigma convergence for my six and for the world.

Run:  python code/q4_trajectories.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

# Accessing functions directly from global workspace instead of 'import utils as u'
panel = load_maddison_panel()
years = panel.index.to_numpy()
print(f"Panel: {panel.shape[1]} countries, {panel.shape[0]} years")

# ---------------------------------------------------------------- numbers
dbl = {iso: doubling_year(panel[iso]) for iso in SIX}
print("\ndoubling years:", dbl)

sd_six = sigma_convergence(panel[SIX])
sd_all = sigma_convergence(panel)
print(f"SD of log GDP pc, six countries: 1950 = {sd_six.loc[1950]:.2f}, "
      f"2022 = {sd_six.loc[2022]:.2f}")
print(f"SD of log GDP pc, 141 countries: 1950 = {sd_all.loc[1950]:.2f}, "
      f"2022 = {sd_all.loc[2022]:.2f}")
print(f"peak of the six-country SD: {sd_six.max():.2f} in {sd_six.idxmax()}; "
      f"world SD: {sd_all.max():.2f} in {sd_all.idxmax()}")

pd.DataFrame({
    "iso3": SIX,
    "country": [NAMES[i] for i in SIX],
    "gdppc_1950": [round(panel.loc[1950, i], 0) for i in SIX],
    "gdppc_2022": [round(panel.loc[2022, i], 0) for i in SIX],
    "ratio_2022_1950": [round(panel.loc[2022, i] / panel.loc[1950, i], 2) for i in SIX],
    "doubling_year": [dbl[i] for i in SIX],
}).to_csv(OUT_DIR / "q4_doubling.csv", index=False)

pd.DataFrame({"year": years, "sd_six": sd_six.to_numpy(),
              "sd_all141": sd_all.to_numpy()}).to_csv(
    OUT_DIR / "q4_sigma_convergence.csv", index=False)

# ---------------------------------------------------------------- figure 4a
fig, ax = plt.subplots(figsize=(8.8, 5.6))

for iso in panel.columns:
    if iso not in SIX:
        ax.plot(years, panel[iso], color=PALETTE["grey"], lw=0.45,
                alpha=0.55, zorder=1)

for iso in SIX:
    is_focus = iso == FOCUS
    ax.plot(years, panel[iso], color=COLORS[iso], lw=2.6 if is_focus else 1.9,
            zorder=4 if is_focus else 3)

ax.set_yscale("log")
ax.set_ylim(600, 95_000)
ax.set_yticks([700, 1_000, 2_000, 5_000, 10_000, 20_000, 50_000])
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(1948, 2032)
ax.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020])
ax.set_ylabel("GDP per capita, log scale (2011 US$)")

ends = np.log(panel.loc[2022, SIX].to_numpy(float))
labels_y = spread_labels(ends, min_gap=0.088)
for iso, ly in zip(SIX, labels_y):
    is_focus = iso == FOCUS
    ax.annotate(f"{NAMES[iso]}  {panel.loc[2022, iso]:,.0f}",
                xy=(2022, panel.loc[2022, iso]), xytext=(2024, np.exp(ly)),
                va="center", ha="left",
                fontsize=9.5 if is_focus else 8.8,
                fontweight="bold" if is_focus else "normal",
                color=COLORS[iso], annotation_clip=False)
    if abs(ly - np.log(panel.loc[2022, iso])) > 0.005:
        ax.plot([2022.4, 2023.6], [panel.loc[2022, iso], np.exp(ly)],
                color=COLORS[iso], lw=0.7, alpha=0.55, clip_on=False)

ax.set_title("One hundred and forty-one trajectories; my six are coloured", fontsize=12, pad=26)
ax.text(0, 1.032, "GDP per capita, 1950\u20132022, log scale. Grey lines are the other 135 "
                  "countries in the balanced Maddison panel; values at the right are 2022 levels.",
        transform=ax.transAxes, fontsize=8.5, color=PALETTE["muted"], va="bottom")
tidy_axes(ax, grid_axis="y")

save(fig, "fig4a_world_trajectories")

# ---------------------------------------------------------------- figure 4b
fig, ax = plt.subplots(figsize=(8.2, 5.2))
tt = np.arange(-10, 26)
ends = {}

for iso in SIX:
    t0 = dbl[iso]
    base = panel.loc[t0, iso]
    xs = tt[(t0 + tt >= 1950) & (t0 + tt <= 2022)]
    vals = [panel.loc[t0 + t, iso] / base * 100 for t in xs]
    is_focus = iso == FOCUS
    ax.plot(xs, vals, color=COLORS[iso], lw=2.6 if is_focus else 1.9,
            marker="o", ms=3.6 if not is_focus else 4.4,
            markeredgecolor="white", markeredgewidth=0.6, zorder=4 if is_focus else 3)
    ends[iso] = vals[-1]

# direct labels, nudged apart so the six stay legible at the right-hand end
lab_y = spread_labels(np.log([ends[i] for i in SIX]), min_gap=0.115)
for iso, ly in zip(SIX, lab_y):
    is_focus = iso == FOCUS
    ax.annotate(f"{NAMES[iso]}  ({dbl[iso]})", xy=(25, ends[iso]),
                xytext=(26.6, np.exp(ly)), va="center", ha="left",
                fontsize=8.8, color=COLORS[iso],
                fontweight="bold" if is_focus else "normal", annotation_clip=False)
    if abs(ly - np.log(ends[iso])) > 0.008:
        ax.plot([25.3, 26.4], [ends[iso], np.exp(ly)], color=COLORS[iso],
                lw=0.7, alpha=0.55, clip_on=False)

ax.axvline(0, color=PALETTE["muted"], lw=0.9, ls=(0, (4, 3)))
ax.axhline(100, color=PALETTE["muted"], lw=0.9, ls=(0, (4, 3)))
ax.set_yscale("log")
ax.set_ylim(45, 620)
ax.set_yticks([60, 80, 100, 150, 200, 300, 400])
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.set_xlim(-11, 34)
ax.set_xticks([-10, -5, 0, 5, 10, 15, 20, 25])
ax.set_xlabel("Years since GDP per capita first doubled  (t = 0)")
ax.set_ylabel("GDP per capita, index (t = 0 is 100), log scale")

ax.annotate("doubling year", xy=(0, 47), xytext=(0.4, 47), fontsize=7.6,
            color=PALETTE["muted"], va="bottom", ha="left")
ax.set_title("Same event, different aftermath: the path after income doubles",
             fontsize=12, pad=26)
ax.text(0, 1.032, "Each country is set to t = 0 in the first year its GDP per capita reached "
                  "twice the 1950 level; the year in brackets is that year.",
        transform=ax.transAxes, fontsize=8.5, color=PALETTE["muted"], va="bottom")
tidy_axes(ax, grid_axis="y")

save(fig, "fig4b_event_time")

# ---------------------------------------------------------------- figure 4c
fig, ax = plt.subplots(figsize=(8.2, 5.0))

ax.plot(years, sd_all, color=PALETTE["muted"], lw=2.0, ls=(0, (5, 2)),
        label="All 141 countries")
ax.plot(years, sd_six, color=COLORS[FOCUS], lw=2.6, label="My six countries")
ax.fill_between(years, sd_six, sd_all, color=PALETTE["grey"], alpha=0.13, lw=0)

for series_obj, col, name in [(sd_all, PALETTE["muted"], "All 141"),
                              (sd_six, COLORS[FOCUS], "My six")]:
    for yr in (1950, 2022):
        ax.plot([yr], [series_obj.loc[yr]], marker="o", ms=6, color=col,
                markeredgecolor="white", markeredgewidth=1.2, zorder=5)
        ax.annotate(f"{series_obj.loc[yr]:.2f}", xy=(yr, series_obj.loc[yr]),
                    xytext=(0, 9 if name == "All 141" else -15),
                    textcoords="offset points", ha="center",
                    fontsize=8.4, color=col, fontweight="bold")

ax.set_xlim(1944, 2028)
ax.set_ylim(0.55, 1.45)
ax.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020])
ax.set_ylabel("SD of log GDP per capita")
ax.legend(loc="upper left", fontsize=8.4, handlelength=2.4, borderaxespad=0.6)
ax.set_title("Both groups drifted apart, but the world drifted apart faster",
             fontsize=12, pad=26)
ax.text(0, 1.032, "Cross-country dispersion of log GDP per capita, 1950\u20132022. "
                  "A rising line is divergence, not convergence.",
        transform=ax.transAxes, fontsize=8.5, color=PALETTE["muted"], va="bottom")
tidy_axes(ax, grid_axis="y")

ax.annotate(f"peak {sd_six.max():.2f}\n({sd_six.idxmax()})",
            xy=(sd_six.idxmax(), sd_six.max()), xytext=(6, 10),
            textcoords="offset points", fontsize=7.4, color=COLORS[FOCUS])

save(fig, "fig4c_sigma_convergence")
