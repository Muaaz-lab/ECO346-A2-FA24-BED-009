"""
ECO346 - Assignment 2 (Fall 2026)
Shared utilities: data access, goalpost scoring, index construction,
the Hodrick-Prescott filter and the house plotting style.

Author : Ahmad Muaaz (FA24-BED-009)
Course : ECO346 Data Visualization Techniques for Economists
"""

from __future__ import annotations

import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import spsolve

# --------------------------------------------------------------------------
# 0. Paths and course data
# --------------------------------------------------------------------------
try:
    ROOT = Path(__file__).resolve().parents[1]
except NameError:
    # Fallback for interactive notebook environments where __file__ is undefined
    ROOT = Path.cwd()

FIG_DIR = ROOT / "figures"
OUT_DIR = ROOT / "output"
for _d in (FIG_DIR, OUT_DIR):
    _d.mkdir(exist_ok=True)

# Data are read straight from the course repository at run time; no local copy.
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data"
WDI_URL = f"{BASE}/wdi_multi.csv"
COUNTRIES_URL = f"{BASE}/countries.csv"
MADDISON_URL = f"{BASE}/mpd2023.csv"

# --------------------------------------------------------------------------
# 1. Assigned countries (Appendix, Section A, FA24-BED-009)
# --------------------------------------------------------------------------
FOCUS = "IRL"                       # country 1 in bold in the appendix
SIX = ["IRL", "SWE", "COL", "TUN", "JPN", "PAK"]   # five assigned + Pakistan
NAMES = {
    "IRL": "Ireland",
    "SWE": "Sweden",
    "COL": "Colombia",
    "TUN": "Tunisia",
    "JPN": "Japan",
    "PAK": "Pakistan",
}

# One colour per country, reused in every figure so the reader can follow a
# country across panels.  The focus country gets the strongest colour.
COLORS = {
    "IRL": "#B2182B",   # focus country - crimson
    "SWE": "#2166AC",   # blue
    "COL": "#E69F00",   # amber
    "TUN": "#7570B3",   # violet
    "JPN": "#1B9E77",   # teal
    "PAK": "#4D4D4D",   # charcoal
}

# --------------------------------------------------------------------------
# 2. Indicator definitions
# --------------------------------------------------------------------------
IND8 = [
    "gdppc_ppp",    # GDP per capita, PPP (constant international $)
    "life_exp",     # life expectancy at birth
    "u5mr",         # under-5 mortality rate (per 1,000 live births)
    "ter_gross",    # gross tertiary enrolment ratio
    "internet",     # individuals using the internet (% of population)
    "lfp_female",   # female labour force participation rate (% 15+)
    "fertility",    # total fertility rate
    "urban",        # urban population (% of total)
]

# Fixed goalposts for the 0-1 scores: (lower, upper).
# u5mr is reversed (200 -> 0), so the lower bound is the "worst" end.
GOALPOSTS = {
    "income":  (np.log(100.0), np.log(75_000.0)),   # scored in logs
    "life":    (20.0, 85.0),
    "child":   (200.0, 0.0),                        # reversed
    "school":  (0.0, 100.0),
    "digital": (0.0, 100.0),
    "women":   (0.0, 100.0),
}

# Short, readable axis labels for the six scores.
SCORE_LABELS = {
    "income": "Income",
    "life": "Life\nexp.",
    "child": "Child\nsurv.",
    "school": "Tertiary",
    "digital": "Internet",
    "women": "Female\nLFP",
}
SCORES = list(GOALPOSTS)                 # income, life, child, school, digital, women
SCORES_5 = SCORES[:5]                    # I1 / I2 use these five


# --------------------------------------------------------------------------
# 3. Data access
# --------------------------------------------------------------------------
def load_wdi_cross_section(year_min: int = 2019, year_max: int = 2024) -> pd.DataFrame:
    """Latest non-missing value of the eight indicators per country, 2019-2024.

    Each indicator is taken from its own most recent year in the window, so a
    country is kept as long as all eight are observed at some point in it.
    Returns 137 countries with no missing values.
    """
    raw = pd.read_csv(WDI_URL, usecols=["iso3", "country", "year"] + IND8)
    raw = raw[raw["year"].between(year_min, year_max)]

    rows = []
    for iso3, grp in raw.groupby("iso3", sort=True):
        rec = {"iso3": iso3}
        for col in IND8:
            obs = grp[["year", col]].dropna().sort_values("year")
            rec[col] = obs[col].iloc[-1] if len(obs) else np.nan
        rows.append(rec)

    cs = pd.DataFrame(rows).dropna(subset=IND8).reset_index(drop=True)
    cs["country"] = cs["iso3"].map(NAMES).fillna(
        raw.drop_duplicates("iso3").set_index("iso3")["country"]
    )
    return cs


def load_maddison_panel(year_min: int = 1950, year_max: int = 2022) -> pd.DataFrame:
    """Balanced 1950-2022 GDP per capita panel, one column per country.

    Keeps only countries with an observation in every year of the window and
    drops RUS, SUN, CSK and YUG, whose territory overlaps successor states.
    Returns a year x country frame with 73 rows and 141 columns.
    """
    raw = pd.read_csv(MADDISON_URL, usecols=["countrycode", "country", "year", "gdppc"])
    win = raw[raw["year"].between(year_min, year_max)]

    n_years = year_max - year_min + 1
    complete = win.groupby("countrycode")["gdppc"].apply(lambda s: s.notna().sum())
    keep = complete[complete == n_years].index
    keep = [c for c in keep if c not in {"RUS", "SUN", "CSK", "YUG"}]

    panel = (
        win[win["countrycode"].isin(keep)]
        .pivot(index="year", columns="countrycode", values="gdppc")
        .sort_index()
    )
    panel.index.name = "year"
    return panel


# --------------------------------------------------------------------------
# 4. Goalpost scoring and composite indices
# --------------------------------------------------------------------------
def goalpost_score(x, lower: float, upper: float) -> np.ndarray:
    """Rescale x to 0-1 with fixed goalposts, cutting at 0 and 1."""
    x = np.asarray(x, dtype=float)
    return np.clip((x - lower) / (upper - lower), 0.0, 1.0)


def score_frame(cs: pd.DataFrame) -> pd.DataFrame:
    """The six 0-1 goalpost scores for every country in the cross-section."""
    out = pd.DataFrame(index=cs.index)
    out["income"] = goalpost_score(np.log(cs["gdppc_ppp"]), *GOALPOSTS["income"])
    out["life"] = goalpost_score(cs["life_exp"], *GOALPOSTS["life"])
    out["child"] = goalpost_score(cs["u5mr"], *GOALPOSTS["child"])
    out["school"] = goalpost_score(cs["ter_gross"], *GOALPOSTS["school"])
    out["digital"] = goalpost_score(cs["internet"], *GOALPOSTS["digital"])
    out["women"] = goalpost_score(cs["lfp_female"], *GOALPOSTS["women"])
    return out


def build_indices(scores: pd.DataFrame) -> pd.DataFrame:
    """I1 (mean of five), I2 (geometric mean of five) and I3 (mean of six)."""
    out = scores.copy()
    out["I1"] = scores[SCORES_5].mean(axis=1)
    # Geometric mean via logs; any zero score makes the geometric mean zero.
    logs = np.log(scores[SCORES_5].to_numpy())
    out["I2"] = np.exp(np.nanmean(logs, axis=1))
    out["I2"] = np.where((scores[SCORES_5] <= 0).any(axis=1), 0.0, out["I2"])
    out["I3"] = scores[SCORES].mean(axis=1)
    return out


def add_ranks(df: pd.DataFrame, cols=("I1", "I2", "I3")) -> pd.DataFrame:
    """Rank 1 = highest score."""
    out = df.copy()
    for c in cols:
        out[f"rank_{c}"] = out[c].rank(ascending=False, method="min").astype(int)
    return out


# --------------------------------------------------------------------------
# 5. Time-series tools
# --------------------------------------------------------------------------
def hp_filter(y, lam: float = 100.0) -> np.ndarray:
    """Hodrick-Prescott trend for annual data.

    Solves min_tau  sum (y_t - tau_t)^2 + lam * sum (Delta^2 tau_t)^2
    as the linear system (I + lam * K'K) tau = y, where K is the
    second-difference operator.  Closed form, no external filter library.
    """
    y = np.asarray(y, dtype=float)
    n = y.size
    k = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n))
    a = sparse.eye(n, format="csc") + lam * (k.T @ k)
    return spsolve(a.tocsc(), y)


def centered_ma(y, window: int = 5) -> np.ndarray:
    """Centred moving average; NaN where a full window is not available."""
    y = np.asarray(y, dtype=float)
    half = window // 2
    out = np.full(y.size, np.nan)
    for i in range(half, y.size - half):
        out[i] = y[i - half : i + half + 1].mean()
    return out


def doubling_year(series: pd.Series) -> int | None:
    """First year in which the series reaches at least twice its 1950 value."""
    base = series.loc[1950]
    hit = series[series >= 2.0 * base]
    return int(hit.index[0]) if len(hit) else None


def sigma_convergence(frame: pd.DataFrame) -> pd.Series:
    """Cross-country SD of log GDP per capita, year by year (sample SD, n-1)."""
    return np.log(frame).std(axis=1, ddof=1)


# --------------------------------------------------------------------------
# 6. House plotting style
# --------------------------------------------------------------------------
PALETTE = {
    "ink": "#1A1A1A",
    "muted": "#6B6B6B",
    "grid": "#DCDCDC",
    "grey": "#B0B0B0",
    "panel": "#F7F7F7",
    "accent": "#B2182B",
}

mpl.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "svg.fonttype": "none",          # keep text editable in the SVG
    "svg.hashsalt": "eco346",        # reproducible element ids in the SVG
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 8,
    "axes.labelsize": 9.5,
    "axes.labelcolor": PALETTE["ink"],
    "axes.edgecolor": PALETTE["grid"],
    "axes.linewidth": 0.9,
    "axes.facecolor": "white",
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": PALETTE["grid"],
    "grid.linewidth": 0.6,
    "grid.alpha": 1.0,
    "xtick.color": PALETTE["muted"],
    "ytick.color": PALETTE["muted"],
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "legend.frameon": False,
    "legend.fontsize": 8.5,
    "lines.linewidth": 1.6,
    "figure.facecolor": "white",
})


def tidy_axes(ax, grid_axis: str = "y") -> None:
    """Remove top/right spines and keep a single light grid direction."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(False)
    ax.grid(True, axis=grid_axis, color=PALETTE["grid"], linewidth=0.6)
    ax.tick_params(length=3, width=0.8)


def save(fig, name: str) -> Path:
    """Save a figure to figures/<name>.svg (and a PNG preview if asked)."""
    path = FIG_DIR / f"{name}.svg"
    fig.savefig(path, format="svg", bbox_inches="tight", pad_inches=0.18,
                transparent=False, facecolor="white",
                metadata={"Date": None})   # no run timestamp, so diffs stay clean
    if os.environ.get("WB_PREVIEW") == "1":
        prev = Path(os.environ.get("WB_PREVIEW_DIR", ROOT / "_preview"))
        prev.mkdir(parents=True, exist_ok=True)
        fig.savefig(prev / f"{name}.png", dpi=150, bbox_inches="tight",
                    pad_inches=0.18, facecolor="white")
    plt.close(fig)
    print(f"  saved figures/{name}.svg")
    return path


def spread_labels(values, min_gap: float) -> np.ndarray:
    """Nudge label positions apart so that no two sit closer than min_gap.

    Simple one-dimensional collision resolution: sort, then push each label
    below its predecessor by at least min_gap, and finally re-centre the block.
    """
    v = np.asarray(values, dtype=float)
    order = np.argsort(v)
    out = v.copy()
    for i in range(1, len(order)):
        prev, cur = order[i - 1], order[i]
        if out[cur] - out[prev] < min_gap:
            out[cur] = out[prev] + min_gap
    shift = (v - out).mean()
    return out + shift
