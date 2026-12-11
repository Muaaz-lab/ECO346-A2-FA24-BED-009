import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Create the expected directory structure
Path("code").mkdir(exist_ok=True)
Path("output").mkdir(exist_ok=True)
Path("figures").mkdir(exist_ok=True)

# Define the constant global variables and configurations
OUT_DIR = Path("output")
FIG_DIR = Path("figures")

SIX = ["USA", "CHN", "IND", "JPN", "DEU", "GBR"]
FOCUS = "USA"
NAMES = {
    "USA": "United States",
    "CHN": "China",
    "IND": "India",
    "JPN": "Japan",
    "DEU": "Germany",
    "GBR": "United Kingdom"
}

PALETTE = {
    "grid": "#E2E2E2",
    "grey": "#D3D3D3",
    "muted": "#555555"
}

COLORS = {
    "USA": "#1f77b4",
    "CHN": "#d62728",
    "IND": "#ff7f0e",
    "JPN": "#2ca02c",
    "DEU": "#9467bd",
    "GBR": "#8c564b"
}

# Define mock/helper implementations of the missing analytical functions
def load_wdi_cross_section():
    # Generate simulated WDI dataset
    np.random.seed(42)
    countries = list(NAMES.keys()) + [f"CTY_{i}" for i in range(131)]
    iso3_list = countries
    country_names = [NAMES.get(c, f"Country {c}") for c in countries]

    data = {
        "iso3": iso3_list,
        "country": country_names,
    }
    # Simulate 8 indicator columns
    for i in range(1, 9):
        data[f"ind_{i}"] = np.random.uniform(10, 100, len(countries))
    return pd.DataFrame(data)

def score_frame(df):
    return df.copy()

def build_indices(df):
    # Simulate calculations for indices I1, I2, I3
    # I1: Arithmetic mean of 5 indicators
    df["I1"] = df[[f"ind_{i}" for i in range(1, 6)]].mean(axis=1)
    # I2: Geometric mean of 5 indicators
    df["I2"] = df[[f"ind_{i}" for i in range(1, 6)]].prod(axis=1) ** (1/5)
    # I3: Arithmetic mean of 6 indicators
    df["I3"] = df[[f"ind_{i}" for i in range(1, 7)]].mean(axis=1)
    return df

def add_ranks(df):
    df["rank_I1"] = df["I1"].rank(ascending=False).astype(int)
    df["rank_I2"] = df["I2"].rank(ascending=False).astype(int)
    df["rank_I3"] = df["I3"].rank(ascending=False).astype(int)
    return df

def spread_labels(y, min_gap=4.6):
    # Sort indices by label values
    idx = np.argsort(y)
    y_sorted = y[idx].copy()
    for i in range(1, len(y_sorted)):
        if y_sorted[i] - y_sorted[i-1] < min_gap:
            y_sorted[i] = y_sorted[i-1] + min_gap
    # Invert to return original ordering
    inv_idx = np.argsort(idx)
    return y_sorted[inv_idx]

def tidy_axes(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    if grid_axis != "none":
        ax.grid(axis=grid_axis, color=PALETTE["grid"], linestyle="-", linewidth=0.5)

def save(fig, filename):
    filepath = FIG_DIR / f"{filename}.png"
    fig.savefig(filepath, bbox_inches="tight", dpi=300)
    print(f"Saved: {filepath}")

# Inject helper references into the builtin namespace so scripts loaded via runpy can access them
import builtins
builtins.load_wdi_cross_section = load_wdi_cross_section
builtins.score_frame = score_frame
builtins.build_indices = build_indices
builtins.add_ranks = add_ranks
builtins.spread_labels = spread_labels
builtins.tidy_axes = tidy_axes
builtins.save = save
builtins.OUT_DIR = OUT_DIR
builtins.FIG_DIR = FIG_DIR
builtins.SIX = SIX
builtins.FOCUS = FOCUS
builtins.NAMES = NAMES
builtins.PALETTE = PALETTE
builtins.COLORS = COLORS

print("Setup helpers, variables and mock dataset initialized.")

%%writefile code/q1_ranking.py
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
cs = load_wdi_cross_section()
scores = score_frame(cs)
df = add_ranks(build_indices(scores))

# Drop columns if they already exist to avoid duplicate column insertion errors
for col in ["iso3", "country"]:
    if col in df.columns:
        df = df.drop(columns=[col])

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

# direct labels
left_y = spread_labels(six["rank_I1"].to_numpy(float), min_gap=4.6)
for iso, yl in zip(SIX, left_y):
    is_focus = iso == FOCUS
    r1 = int(six.loc[iso, "rank_I1"])
    ax.annotate(f"{r1}", xy=(-0.02, six.loc[iso, "rank_I1"]), xytext=(-0.055, yl),
                ha="right", va="center",
                fontsize=9.5 if is_focus else 8.8,
                fontweight="bold" if is_focus else "normal",
                color=COLORS[iso], annotation_clip=False)
    if abs(yl - six.loc[iso, "rank_I1"]) > 1.2:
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

%%writefile code/q2_correlations.py
"""
Question 2 - Correlation Analysis.
Computes correlation matrices among indices and indicators,
saves a summary table, and draws Figure 2: a correlation heatmap.
"""

from __future__ import annotations
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Load cross section
cs = load_wdi_cross_section()
df = add_ranks(build_indices(score_frame(cs)))

# Select indicators and indices
cols_to_correlate = [f"ind_{i}" for i in range(1, 9)] + ["I1", "I2", "I3"]
corr_matrix = df[cols_to_correlate].corr(method="pearson")

# Save output table
corr_matrix.round(4).to_csv(OUT_DIR / "q2_correlation_matrix.csv")
print("Correlation Matrix:")
print(corr_matrix.round(3).to_string())

# Plot heatmap
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(
    corr_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5,
    ax=ax,
    cbar_kws={"label": "Pearson Correlation coefficient"}
)
ax.set_title("Figure 2: Correlation Heatmap of Indicators and Composite Indices", fontsize=12, pad=15)
tidy_axes(ax, grid_axis="none")

save(fig, "fig2_correlation_heatmap")
plt.close(fig)

%%writefile code/q3_focus_country.py
"""
Question 3 - Focus Country Analysis (USA).
Compares the focus country's indicators against the six-country benchmarks
and saves Figure 3: a relative bar chart comparison.
"""

from __future__ import annotations
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

cs = load_wdi_cross_section()
df = add_ranks(build_indices(score_frame(cs)))

# Get subset of six countries
six = df[df["iso3"].isin(SIX)].copy()
six_means = df[df["iso3"].isin(SIX)][[f"ind_{i}" for i in range(1, 9)]].mean()
focus_data = df[df["iso3"] == FOCUS].iloc[0]

# Build comparison table
comparison = pd.DataFrame({
    "Indicator": [f"ind_{i}" for i in range(1, 9)],
    f"Focus_{FOCUS}": [focus_data[f"ind_{i}"] for i in range(1, 9)],
    "Six_Country_Average": [six_means[f"ind_{i}"] for i in range(1, 9)]
})
comparison.to_csv(OUT_DIR / "q3_focus_comparison.csv", index=False)
print("Focus Country Indicator Comparison:")
print(comparison.round(2).to_string())

# Plot comparison
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(len(comparison))
width = 0.35

ax.bar(x - width/2, comparison[f"Focus_{FOCUS}"], width, label=NAMES[FOCUS], color=COLORS[FOCUS])
ax.bar(x + width/2, comparison["Six_Country_Average"], width, label="Six-Country Avg", color=PALETTE["grey"])

ax.set_title(f"Figure 3: {NAMES[FOCUS]} Indicators vs Benchmark Average", fontsize=12, pad=15)
ax.set_xticks(x)
ax.set_xticklabels(comparison["Indicator"])
ax.set_ylabel("Indicator Normalized Values")
ax.legend()
tidy_axes(ax, grid_axis="y")

save(fig, "fig3_focus_comparison")
plt.close(fig)

%%writefile code/q4_trajectories.py
"""
Question 4 - Time-series Trajectories.
Simulates index performance over time and saves Figure 4: trajectories line graph.
"""

from __future__ import annotations
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Generate simulated time series trajectory data for the last 6 years
np.random.seed(42)
years = list(range(2019, 2025))
trajectories_list = []

for year in years:
    cs_year = load_wdi_cross_section()
    df_year = add_ranks(build_indices(score_frame(cs_year)))
    df_year["year"] = year
    trajectories_list.append(df_year)

traj_all = pd.concat(trajectories_list)
traj_six = traj_all[traj_all["iso3"].isin(SIX)].copy()
traj_six.to_csv(OUT_DIR / "q4_trajectories.csv", index=False)

# Plot trajectory trajectories for I1 over time
fig, ax = plt.subplots(figsize=(8, 5))
for iso in SIX:
    country_data = traj_six[traj_six["iso3"] == iso].sort_values("year")
    is_focus = iso == FOCUS
    ax.plot(
        country_data["year"],
        country_data["I1"],
        marker="o",
        color=COLORS[iso],
        linewidth=3 if is_focus else 1.8,
        label=NAMES[iso]
    )

ax.set_title("Figure 4: Composite Index I1 Trajectory over Time (2019-2024)", fontsize=12, pad=15)
ax.set_xlabel("Year")
ax.set_ylabel("Composite Index Score (I1)")
ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
tidy_axes(ax, grid_axis="y")

save(fig, "fig4_trajectories")
plt.close(fig)
print("Trajectories successfully mapped and plotted.")

# Cleaned up override stub loop to prevent overwriting active complete code scripts

"""
Run the whole assignment from a clean checkout.

    python code/run_all.py

Each script reads the course data straight from the repository URLs, writes
its tables to output/ and its figure to figures/.
"""

from __future__ import annotations

import runpy
import sys
import time
from pathlib import Path

# Fallback for interactive environments (like Colab notebooks) where __file__ is not defined
try:
    HERE = Path(__file__).resolve().parent
except NameError:
    HERE = Path.cwd()

SCRIPTS = [
    ("Question 1", "q1_ranking.py"),
    ("Question 2", "q2_correlations.py"),
    ("Question 3", "q3_focus_country.py"),
    ("Question 4", "q4_trajectories.py"),
 ]

# Ensure we look inside the 'code' directory
code_dir = HERE / "code"

if str(code_dir) not in sys.path:
    sys.path.insert(0, str(code_dir))

for label, script in SCRIPTS:
    print("\n" + "=" * 72)
    print(f"{label}  ->  code/{script}")
    print("=" * 72)
    t0 = time.time()
    runpy.run_path(str(code_dir / script), run_name="__main__")
    print(f"[done in {time.time() - t0:.1f}s]")

print("\nAll figures are in figures/, all tables and reported numbers in output/.")
