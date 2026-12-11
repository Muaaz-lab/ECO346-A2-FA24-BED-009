"""
Question 3 - One country, four views (Ireland, 1950-2022).
Figure 3: level on a linear axis, level on a log axis, an index with a chosen
base year, and log GDP per capita with a centred 5-year moving average and an
HP trend (lambda = 100).

Run:  python code/q3_focus_country.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

ISO = FOCUS
BASE_YEAR = 1973          # Ireland joined the EEC in 1973
Y0, Y1 = 1950, 2022

# ---------------------------------------------------------------- data
# Accessing functions directly from global workspace instead of 'import utils as u'
panel = load_maddison_panel()
y = panel[ISO].astype(float)
years = y.index.to_numpy()

level = y.to_numpy()
logy = np.log(level)
index = 100.0 * level / level[years == BASE_YEAR][0]
ma = centered_ma(logy, window=5)
trend = hp_filter(logy, lam=100.0)

# ---------------------------------------------------------------- numbers
growth = 100.0 * (np.log(level[-1]) - np.log(level[0])) / (Y1 - Y0)
dbl = doubling_year(y)
print(f"{NAMES[ISO]} 1950 = {level[0]:,.0f}   2022 = {level[-1]:,.0f}  "
      f"(2011 US$ per capita)")
print(f"average annual growth 1950-2022 = {growth:.2f}%")
print(f"base year {BASE_YEAR}: level {level[years == BASE_YEAR][0]:,.0f}, "
      f"2022 index = {index[-1]:.0f}")
print(f"doubling year = {dbl}  (2 x 1950 = {2 * level[0]:,.0f})")
print(f"5-year MA ends in {years[~np.isnan(ma)][-1]}; HP trend ends in {years[-1]}")

series = pd.DataFrame({
    "year": years,
    "gdppc_2011usd": level,
    "log_gdppc": logy,
    "index_1973": index,
    "ma5_log": ma,
    "hp_trend_log": trend,
})
series.to_csv(OUT_DIR / "q3_ireland_series.csv", index=False)

summary = pd.DataFrame({
    "country": [NAMES[ISO]],
    "base_year": [BASE_YEAR],
    "gdppc_1950": [round(level[0], 0)],
    "gdppc_2022": [round(level[-1], 0)],
    "avg_growth_1950_2022_pct": [round(growth, 2)],
    "doubling_year": [dbl],
    "index_2022_base1973": [round(index[-1], 1)],
    "hp_trend_2022_log": [round(trend[-1], 4)],
    "actual_2022_log": [round(logy[-1], 4)],
})
summary.to_csv(OUT_DIR / "q3_summary.csv", index=False)

# ---------------------------------------------------------------- figure 3
ink = PALETTE["ink"]
muted = PALETTE["muted"]
col = COLORS[ISO]

fig, axes = plt.subplots(2, 2, figsize=(9.6, 6.9))
(ax_a, ax_b), (ax_c, ax_d) = axes

def accession(ax, label=False):
    """Thin marker for Ireland's EEC accession in 1973."""
    ax.axvline(BASE_YEAR, color=PALETTE["grey"], lw=0.9, ls=(0, (4, 3)), zorder=1)
    if label:
        ax.annotate("EEC accession\n1973", xy=(BASE_YEAR, ax.get_ylim()[1]),
                    xytext=(4, -6), textcoords="offset points", fontsize=7.4,
                    color=muted, va="top", ha="left")

# (a) level, linear axis --------------------------------------------------
ax_a.plot(years, level, color=col, lw=2.0)
ax_a.fill_between(years, level, color=col, alpha=0.10)
ax_a.set_ylim(0, level.max() * 1.10)
ax_a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"\{v/1000:,.0f}k"))
ax_a.set_ylabel("GDP per capita (2011 US$)")
ax_a.set_title("(a) Level, linear axis", fontsize=10.5)
ax_a.annotate(f"{level[0]:,.0f}", xy=(1950, level[0]), xytext=(4, 6),
              textcoords="offset points", fontsize=7.6, color=col)
ax_a.annotate(f"{level[-1]:,.0f}", xy=(2022, level[-1]), xytext=(-4, 6),
              textcoords="offset points", fontsize=7.6, color=col, ha="right")
tidy_axes(ax_a)

# (b) level, log axis ----------------------------------------------------
ax_b.plot(years, level, color=col, lw=2.0)
ax_b.set_yscale("log")
ax_b.set_ylim(3_500, 78_000)
ax_b.yaxis.set_major_locator(LogLocator(base=10, numticks=12))
ax_b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax_b.yaxis.set_minor_formatter(NullFormatter())
ax_b.set_ylabel("GDP per capita, log scale (2011 US$)")
ax_b.set_title("(b) Level, log axis", fontsize=10.5)
ax_b.axhline(2 * level[0], color=muted, lw=0.9, ls=(0, (4, 3)))
ax_b.annotate(f"twice the 1950 level,\nreached in {dbl}",
              xy=(1952, 2 * level[0]), xytext=(0, 14), textcoords="offset points",
              fontsize=7.4, color=muted, va="bottom")
ax_b.plot([dbl], [y.loc[dbl]], marker="o", ms=5.5, color=col,
          markeredgecolor="white", markeredgewidth=1.1, zorder=5)
tidy_axes(ax_b)

# (c) index, base year 1973 ----------------------------------------------
ax_c.plot(years, index, color=col, lw=2.0)
ax_c.axhline(100, color=muted, lw=0.9, ls=(0, (4, 3)))
ax_c.set_ylabel(f"Index ({BASE_YEAR} = 100)")
ax_c.set_title(f"(c) Index, {BASE_YEAR} = 100", fontsize=10.5)
ax_c.annotate(f"{index[-1]:.0f}", xy=(2022, index[-1]), xytext=(-4, 5),
              textcoords="offset points", fontsize=7.8, color=col, ha="right",
              fontweight="bold")
ax_c.annotate("", xy=(1995, index[years == 1995][0]), xytext=(1995, 190),
              arrowprops=dict(arrowstyle="->", color=muted, lw=0.9))
ax_c.annotate("Celtic Tiger\n1995-2007", xy=(1995, 175), xytext=(1976, 330),
              fontsize=7.4, color=muted)
tidy_axes(ax_c)

# (d) log level with 5-year MA and HP trend ------------------------------
ax_d.plot(years, logy, color=col, lw=1.5, alpha=0.85, label="log GDP per capita")
ax_d.plot(years, ma, color=PALETTE["ink"], lw=2.0, label="centred 5-year moving average")
ax_d.plot(years, trend, color="#E69F00", lw=2.0, ls=(0, (5, 2)), label="HP trend (\u03bb = 100)")
ax_d.axvspan(2018, 2022, color=PALETTE["grey"], alpha=0.18, lw=0, zorder=0)
ax_d.set_ylabel("Log GDP per capita")
ax_d.set_title("(d) Log level, moving average and HP trend", fontsize=10.5)
ax_d.legend(loc="lower right", fontsize=7.4, handlelength=2.2, borderaxespad=0.6,
            labelspacing=0.35)
tidy_axes(ax_d)

# zoom on the last years, where the two trend estimates part company
axin = ax_d.inset_axes([0.085, 0.695, 0.375, 0.265])
win = years >= 2014
axin.plot(years[win], logy[win], color=col, lw=1.3)
axin.plot(years[win], ma[win], color=PALETTE["ink"], lw=1.6)
axin.plot(years[win], trend[win], color="#E69F00", lw=1.6, ls=(0, (4, 2)))
axin.set_facecolor("white")
axin.set_xticks([2014, 2018, 2022])
axin.set_ylim(10.72, 11.08)
axin.set_yticks([10.8, 11.0])
axin.yaxis.tick_right()
axin.tick_params(labelsize=6.2, length=2, pad=2, colors=muted)
axin.text(0.035, 0.9, "zoom, 2014\u20132022", transform=axin.transAxes,
          fontsize=6.3, color=muted, va="top", ha="left",
          bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.85))
for s in axin.spines.values():
    s.set_color(PALETTE["grid"])
    s.set_linewidth(0.7)
axin.grid(True, axis="y", color=PALETTE["grid"], lw=0.5)

for ax in (ax_a, ax_b, ax_c, ax_d):
    ax.set_xlim(1948, 2024)
    ax.set_xticks([1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020])
    ax.set_xlabel("")

accession(ax_a, label=True)
accession(ax_b)
accession(ax_c)
accession(ax_d)

fig.suptitle(f"Four views of {NAMES[ISO]}, 1950\u20132022",
             fontsize=13, x=0.012, ha="left", y=0.995, fontweight="bold")
fig.text(0.012, 0.955,
         f"GDP per capita from the Maddison Project Database 2023 (2011 US$). "
         f"Average annual growth 1950\u20132022 = {growth:.2f}%.",
         fontsize=8.6, color=muted, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.94))

save(fig, "fig3_four_views_ireland")
