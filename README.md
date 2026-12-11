<div align="center">

# ECO346 · Assignment 2

### Ranking, profiles, trends and convergence: Ireland, Sweden, Colombia, Tunisia, Japan and Pakistan

**Data Visualization Techniques for Economists** · Fall 2026 · Section A

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![matplotlib](https://img.shields.io/badge/Figures-matplotlib%20%C2%B7%20SVG-11557C)
![Cross-section](https://img.shields.io/badge/Cross--section-137%20countries-B2182B)
![Panel](https://img.shields.io/badge/Panel-141%20countries%20%C3%97%2073%20years-2166AC)

</div>

| | |
|---|---|
| **Student** | Ahmad Muaaz |
| **Registration number** | FA24-BED-009 |
| **Course** | ECO346 — Data Visualization Techniques for Economists (3(2,1)) |
| **Programme** | BS Economics with Data Science, Semester 5, Batch FA24-BEDS |
| **Instructor** | Dr. Rafi Amir-ud-Din |
| **Institution** | COMSATS University Islamabad, Lahore Campus |
| **Due** | 16 December 2026, 11:59 pm |
| **Language** | Python (pandas, numpy, matplotlib, scipy) |

---

## Assigned countries

Five countries from the Appendix for FA24-BED-009, plus Pakistan as the common
benchmark. Ireland is the focus country and is highlighted in every figure.

| Role | Country | ISO3 | GDP per capita 2022 | Rank on I1 |
|:--|:--|:--:|--:|--:|
| **Focus** | **Ireland** | **IRL** | **60,257** | **13** |
| 2 | Sweden | SWE | 47,126 | 10 |
| 3 | Colombia | COL | 14,469 | 68 |
| 4 | Tunisia | TUN | 10,914 | 89 |
| 5 | Japan | JPN | 38,269 | 38 |
| Benchmark | Pakistan | PAK | 5,532 | 116 |

GDP per capita in 2011 US$, Maddison Project Database 2023. Ranks are out of 137
countries on the index of Question 1.

---

## Results at a glance

| Question | Reported quantity | Value |
|:--|:--|:--|
| **1** | World rank of Ireland under I1 / I2 / I3 | **13 / 16 / 14** |
| **1** | Mean absolute rank shift, formula change (I1→I2) | 1.33 places (six) · 2.51 (all 137) |
| **1** | Mean absolute rank shift, indicator change (I1→I3) | 3.83 places (six) · 4.38 (all 137) |
| **2** | Least correlated indicator | **Female labour force participation** (mean \|ρ\| = 0.04) |
| **3** | Base year for the index | **1973** (EEC accession) |
| **3** | Average annual growth of GDP per capita, 1950–2022 | **3.32 %** |
| **4** | Doubling year of Ireland | **1974** |
| **4** | SD of log GDP per capita across the six, 1950 / 2022 | **0.83 / 0.95** |

---

## Repository layout

```
ECO346-A2-FA24-BED-009/
├── README.md                  written answers, figures and reported numbers
├── requirements.txt           four packages, no pinned binaries
├── .gitignore
├── code/
│   ├── utils.py               data access, goalposts, indices, HP filter, house style
│   ├── q1_ranking.py          Question 1  →  Figure 1
│   ├── q2_correlations.py     Question 2  →  Figures 2a, 2b
│   ├── q3_focus_country.py    Question 3  →  Figure 3
│   ├── q4_trajectories.py     Question 4  →  Figures 4a, 4b, 4c
│   └── run_all.py             runs the four scripts in order
├── figures/                   seven SVG figures, one per panel of the brief
└── output/                    nine CSV tables holding every number quoted here
```

## Reproducing everything

```bash
git clone https://github.com/Muaaz-lab/ECO346-A2-FA24-BED-009.git
cd ECO346-A2-FA24-BED-009
pip install -r requirements.txt
python code/run_all.py
```

The scripts read the three course files directly from
`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/` on every run;
no local copy of the data is kept in the repository. Each script also prints the
sample sizes it obtains (137 countries in the cross-section, 141 in the panel),
so the two checks built into the brief can be verified from the console output.
Every figure is written as SVG to `figures/`; every table quoted below is written
to `output/`.

---

# Question 1 — Ranking the world three ways

### Method

Eight indicators are taken from `wdi_multi.csv`, each at its latest available
year between 2019 and 2024; countries missing any of the eight are dropped,
leaving **137 countries**. Six are converted to 0–1 scores with the fixed
goalposts in the brief — GDP per capita in logs between ln 100 and ln 75,000,
life expectancy 20–85, under-5 mortality reversed from 200 to 0, and tertiary
enrolment, internet use and female participation each 0–100 — with the scores cut
at 0 and 1. Fertility and the urban share have no goalposts and enter only
Question 2.

* **I1** — arithmetic mean of the five scores (income, life, child survival, schooling, internet).
* **I2** — geometric mean of the same five, computed in logs.
* **I3** — arithmetic mean of all six, i.e. I1 plus female participation.

Countries are ranked on each index, rank 1 being the highest score.

![Figure 1](figures/fig1_rank_slopegraph.svg)

*Figure 1. World rank of the six countries under the three indices, 137
countries. Grey lines are the other 131 countries; the axis is inverted so that
rank 1 sits at the top.*

### Answer

> Changing the indicators moved the ranks more. Adding women's participation
> shifted my six countries by 3.8 places on average; switching to the geometric
> mean shifted them by 1.3 (4.4 against 2.5 over all 137). The reason is
> correlation. Income, life expectancy, child survival, schooling and internet
> use are five readings of one dimension, correlating between 0.72 and 0.88, so a
> different formula reshuffles almost nobody: the geometric mean only penalises
> countries whose five scores disagree, and mine rarely do. Female participation
> correlates at 0.13 or less with the rest, so it adds information the index
> lacked, and countries where income and participation disagree move — Tunisia by
> seven places, Pakistan by twelve. A league table is not a ranking of welfare:
> the order is an artefact of goalposts, weights and formula.

### Reported

**World ranks of Ireland: I1 = 13, I2 = 16, I3 = 14** (of 137).

| Country | I1 | I2 | I3 | Rank I1 | Rank I2 | Rank I3 |
|:--|--:|--:|--:|--:|--:|--:|
| Sweden | 0.948 | 0.947 | 0.893 | 10 | 10 | 9 |
| **Ireland** | **0.940** | **0.936** | **0.883** | **13** | **16** | **14** |
| Japan | 0.881 | 0.871 | 0.827 | 38 | 40 | 40 |
| Colombia | 0.802 | 0.792 | 0.754 | 68 | 66 | 68 |
| Tunisia | 0.738 | 0.706 | 0.660 | 89 | 89 | 96 |
| Pakistan | 0.548 | 0.457 | 0.497 | 116 | 117 | 128 |

Full table for all 137 countries: [`output/q1_indices_all137.csv`](output/q1_indices_all137.csv).

---

# Question 2 — How the indicators move together

### Method

Spearman rank correlations are computed across the 137 countries on all eight
indicators, with GDP per capita in logs. The seven correlated indicators are
ordered by hierarchical clustering (average linkage on the distance 1 − ρ);
female participation, which is uncorrelated with all of them, is placed last, so
the eye reads it as a detached row and column. Figure 2b shows the six goalpost
scores as small multiples, each country drawn against all 137 as a pale
reference cloud.

![Figure 2a](figures/fig2a_correlation_heatmap.svg)

*Figure 2a. Spearman rank correlations among the eight indicators, 137 countries,
diverging palette centred on zero.*

![Figure 2b](figures/fig2b_country_profiles.svg)

*Figure 2b. Profiles on the six goalpost scores. Grey lines are all 137
countries; the coloured line is the named country.*

### Answer

> Female labour force participation is the least correlated indicator: its mean
> absolute correlation with the other seven is 0.04, and its strongest link, with
> income, is only 0.13. An index that includes it therefore measures a second,
> nearly independent dimension rather than measuring development more precisely,
> which is why I3 reorders countries instead of refining I1.
>
> Ireland is the clearest departure. It holds the top income score of all 137
> countries, yet ranks 27th on child survival, 30th on tertiary enrolment and
> 36th on female participation, whereas the heatmap's income–schooling
> correlation of 0.76 predicts a top-income country near the top on schooling.
>
> Small multiples make each country's profile and its level against the world
> easy to read; they make it hard to follow a single indicator across countries,
> which is what the heatmap does.

### Reported

**Least correlated indicator: female labour force participation** — mean |ρ| with
the other seven = 0.04, maximum 0.13 (income), minimum 0.00 (urban share).

| Indicator | Mean \|ρ\| with the other seven |
|:--|--:|
| Female labour force participation | **0.04** |
| Urban share | 0.56 |
| Fertility | 0.63 |
| Tertiary enrolment | 0.64 |
| Internet use | 0.66 |
| Life expectancy | 0.69 |
| Under-5 mortality | 0.69 |
| Income (log GDP pc) | 0.70 |

Full matrix: [`output/q2_spearman_matrix.csv`](output/q2_spearman_matrix.csv).

---

# Question 3 — One country, four views

### Method

Ireland only, 1950–2022, from `mpd2023.csv`. Panel (a) is the level on a linear
axis, (b) the same level on a log axis, (c) an index equal to 100 in the base
year 1973, and (d) log GDP per capita with a centred five-year moving average and
an HP trend at λ = 100. The HP trend is solved directly as
(I + λK′K)τ = y, where K is the second-difference operator, so no filter library
is needed. The moving average is centred, so it needs two years on each side and
therefore stops in 2020; the HP trend is two-sided and runs to 2022 but is
endpoint-biased.

![Figure 3](figures/fig3_four_views_ireland.svg)

*Figure 3. Four views of Ireland, 1950–2022. The dashed vertical line marks EEC
accession in 1973, the base year of panel (c).*

### Answer

> Panel (b) is truer. Growth is proportional, and only a log axis makes equal
> vertical distances equal growth rates. On the linear axis 1950–1995 collapses
> into a flat line and the recent surge dominates; on the log axis those decades
> show a steady climb, accelerating after 1995 and again after 2015.
>
> I chose 1973 because Ireland joined the EEC that year, a plausible structural
> break, and because income doubled just after it. A 1950 base would put 2022 at
> 1,095 and turn the 1973–1995 plateau into a pause inside a long boom; a 1995
> base would set 100 at the start of the Celtic Tiger and erase all before it.
>
> In 2018–2022 the centred average can only reach 2020, since it needs two
> future years, so it averages across the 2020 dip: 10.97 against an actual 10.92.
> The HP trend reaches 2022 but bends up towards the rebound, 10.99 against an
> actual 11.01. Neither line is "the" trend.

### Reported

* **Base year: 1973**, when Ireland joined the European Economic Community.
* **Average annual growth of GDP per capita, 1950–2022 = 3.32 %**, computed as
  100 × (ln 60,257 − ln 5,504) / 72.

| Series | 1950 | 1973 | 2022 |
|:--|--:|--:|--:|
| GDP per capita (2011 US$) | 5,504 | 10,946 | 60,257 |
| Index, 1973 = 100 | 50.3 | 100.0 | 550.5 |

Series with the moving average and HP trend:
[`output/q3_ireland_series.csv`](output/q3_ireland_series.csv).

---

# Question 4 — My countries among the world's trajectories

### Method

The balanced Maddison panel (141 countries, 1950–2022). Figure 4a plots all 141
series on a log axis with the six highlighted and labelled at the right-hand end.
Figure 4b sets t = 0 in the first year each country's GDP per capita reached twice
its 1950 value and indexes the series to 100 there. Figure 4c plots the standard
deviation of log GDP per capita across the six and across all 141, year by year;
the standard deviation is the sample one (n − 1), the convention of `sd()` in R
and Stata.

![Figure 4a](figures/fig4a_world_trajectories.svg)

*Figure 4a. All 141 countries, log GDP per capita, 1950–2022; the six assigned
countries are coloured and labelled with their 2022 level.*

![Figure 4b](figures/fig4b_event_time.svg)

*Figure 4b. Event time: each series is set to 100 in its own doubling year.*

![Figure 4c](figures/fig4c_sigma_convergence.svg)

*Figure 4c. Sigma convergence: dispersion of log GDP per capita within the six
and within the world.*

### Answer

> My six diverged: the standard deviation of log GDP per capita rose from 0.83 to
> 0.95, after peaking at 1.05 in 2002. The world diverged more sharply, from 0.94
> to 1.27, and is still widening. So dispersion grew inside my group, but far
> less than globally, and it has fallen since 2002 as Ireland overtook Sweden
> while Japan stalled.
>
> Figure 4b shows timing, which 4a hides. Japan doubled by 1960 and then grew
> fastest; Ireland waited until 1974 and grew fastest afterwards; Pakistan and
> Colombia doubled late and then slowed. In 4a these are six gently rising lines;
> in event time their shapes differ sharply.
>
> Six countries are not a sample. The dispersion of six numbers describes those
> six and nothing more: dropping Ireland moves the 2022 value from 0.95 to 0.89,
> which turns divergence into near-stability. No conclusion about global
> convergence follows from a group chosen by registration number.

### Reported

* **Doubling year of Ireland: 1974** (2 × 5,504 = 11,008, first reached in 1974).
* **SD of log GDP per capita across the six: 0.83 in 1950, 0.95 in 2022.**

| Country | GDP pc 1950 | GDP pc 2022 | Ratio 2022/1950 | Doubling year |
|:--|--:|--:|--:|--:|
| Japan | 3,062 | 38,269 | 12.5 | 1960 |
| Tunisia | 1,777 | 10,914 | 6.1 | 1972 |
| Sweden | 10,742 | 47,126 | 4.4 | 1973 |
| **Ireland** | **5,504** | **60,257** | **10.9** | **1974** |
| Pakistan | 1,025 | 5,532 | 5.4 | 1983 |
| Colombia | 3,432 | 14,469 | 4.2 | 1986 |

| Dispersion of log GDP per capita | 1950 | 2002 | 2022 |
|:--|--:|--:|--:|
| My six countries | 0.83 | 1.05 | 0.95 |
| All 141 countries | 0.94 | 1.26 | 1.27 |

Full series: [`output/q4_sigma_convergence.csv`](output/q4_sigma_convergence.csv).

---

## Google Form submission

| Field | Entry |
|:--|:--|
| Registration number and section | FA24-BED-009, Section A |
| Public repository | https://github.com/Muaaz-lab/ECO346-A2-FA24-BED-009 |
| Q1: world ranks of the focus country under I1, I2, I3 | 13, 16, 14 |
| Q1: written answer | Question 1, *Answer* above |
| Q2: least correlated indicator | Female labour force participation |
| Q2: written answer | Question 2, *Answer* above |
| Q3: base year | 1973 |
| Q3: average annual growth rate, 1950–2022 | 3.32 % |
| Q3: written answer | Question 3, *Answer* above |
| Q4: doubling year of the focus country | 1974 |
| Q4: SD of log GDP per capita, 1950 and 2022 | 0.83 and 0.95 |
| Q4: written answer | Question 4, *Answer* above |

---

## Method notes

1. **Cross-section.** For each country and indicator, the latest non-missing year
   in 2019–2024 is used, so the eight values need not come from the same year;
   this is what reproduces the expected 137 countries. Keeping only countries
   observed in a single common year gives a different, smaller sample.
2. **Panel.** 1950–2022, countries observed in all 73 years, with RUS, SUN, CSK
   and YUG dropped: 141 countries. Both counts are printed at run time and match
   the brief.
3. **Geometric mean.** Computed as exp(mean of log scores). No country in the
   sample scores zero on any of the five indicators, so I2 is defined for all 137
   countries; the code guards the zero case explicitly anyway.
4. **HP filter.** λ = 100 for annual data, solved as a linear system rather than
   through a library, so the trend is exactly reproducible.
5. **Moving average.** Centred, five terms, undefined in the first and last two
   years; the plotted line therefore ends in 2020 while the HP trend reaches 2022.
6. **Standard deviation.** Sample standard deviation (ddof = 1), matching the
   default of `sd()` in R and Stata; with n = 6 this is about 10 % larger than the
   population standard deviation.
7. **Colour.** One colour per country, used in every figure, so a country can be
   followed from Figure 1 to Figure 4c. The focus country is the strongest colour
   and is bold in every label.

## Data sources

* World Development Indicators, via `wdi_multi.csv` and `countries.csv` in the
  course repository.
* Maddison Project Database 2023, via `mpd2023.csv` in the course repository
  (GDP per capita in 2011 US$).
* Course notes, Chapters 5 and 6: ranking and composite indices; relationships
  and profiles; the single series, trend and cycle; many trajectories, event time
  and convergence.

## Declaration

This is individual work. The code, figures and written answers are my own; the
data are the course files, read from the repository URLs at run time.
