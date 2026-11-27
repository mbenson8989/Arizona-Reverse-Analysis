# Arizona 2026 Full Reversal Analysis

> **2026 data are official.** The Arizona state canvass was certified Nov 23, 2026. All county figures come from the Arizona Secretary of State. This is a hypothesis analysis: it shows what the results would be if the measured gap were removed. It does not prove that anything happened.

**When you remove the injection equation / share injection, this is what happens:** every statewide partisan race on the 2026 Arizona ballot flips from the Democrat to the Republican.

## Results by race

Each race is measured on its own. The same voters cast all of these races, so the totals are **never added together**.

| Race | Democrat measured | Votes removed | Margin actual (D−R) | Margin, injection off | Margin, removed only | Flips? |
|---|---|---|---|---|---|---|
| Governor | Katie Hobbs / John Giles | **514,807** | +340,431 (+13.20 pts) | −689,183 (-26.72 pts) | −174,376 | Yes, D → R |
| Secretary of State | Adrian Fontes | **472,511** | +289,167 (+11.32 pts) | −655,855 (-25.67 pts) | −183,344 | Yes, D → R |
| Attorney General | Kris Mayes | **480,964** | +281,805 (+11.06 pts) | −680,123 (-26.69 pts) | −199,159 | Yes, D → R |
| State Treasurer | Nick Mansour | **419,415** | +197,117 (+7.81 pts) | −641,713 (-25.41 pts) | −222,298 | Yes, D → R |
| Superintendent of Public Instruction | Teresa Leyba Ruiz | **402,580** | +165,813 (+6.56 pts) | −639,347 (-25.28 pts) | −236,767 | Yes, D → R |
| State Mine Inspector | Brian Matlock | **358,240** | +139,020 (+5.58 pts) | −577,460 (-23.16 pts) | −219,220 | Yes, D → R |
| Corporation Commission (seat pairing 1) | Clara Pratte | **534,072** | +184,902 (+3.95 pts) | −883,242 (-18.85 pts) | −349,170 | Yes, D → R |
| Corporation Commission (seat pairing 2) | Jonathon Hill | **446,990** | +203,981 (+4.35 pts) | −689,999 (-14.72 pts) | −243,009 | Yes, D → R |

*Injection off* moves the removed votes from the Democrat to the Republican, county by county (the race total stays the same). *Removed only* deletes them without giving them to anyone. Both flip every race.

### Corporation Commission (vote for 2)

Each Democrat is measured separately. Clara Pratte is paired with Kevin Thompson and Jonathon Hill with Ralph Heap (by ballot order within party). The top two win.

| Candidate | Party | Votes actual | Injection off | Removed only |
|---|---|---|---|---|
| Pratte | DEM | 1,276,108 | 742,036 | 742,036 |
| Hill | DEM | 1,224,900 | 777,910 | 777,910 |
| Thompson | REP | 1,091,206 | 1,625,278 | 1,091,206 |
| Heap | REP | 1,020,919 | 1,467,909 | 1,020,919 |
| Cease | GRN | 70,804 | 70,804 | 70,804 |

The actual winners are Pratte and Hill. With the injection removed, under either version, the seats go to Thompson and Heap.

## Arizona constants

The Governor race uses Arizona's own locked 2026 line, **gap = 24.2672 × (D/100) + 14.4575**. The offset is **b = 14.4575 points**. Each other race uses its own fit to the same 15 counties, rounded to 4 decimals. That is the Kansas, Texas and Iowa convention. No other state's constants or denominators are used.

| Race | m | b (offset) | R² | Removal from offset | Removal from residuals | Offset share |
|---|---|---|---|---|---|---|
| Governor (Katie Hobbs / John Giles) | 24.2672 | 14.4575 | 0.1901 | 377,184 | 137,623 | 73.3% |
| Secretary of State (Adrian Fontes) | 25.5927 | 12.6039 | 0.1864 | 328,825 | 143,685 | 69.6% |
| Attorney General (Kris Mayes) | 26.0586 | 13.341 | 0.2039 | 348,055 | 132,907 | 72.4% |
| State Treasurer (Nick Mansour) | 27.0474 | 11.1748 | 0.2168 | 291,541 | 127,876 | 69.5% |
| Superintendent of Public Instruction (Teresa Leyba Ruiz) | 27.4464 | 11.2278 | 0.2398 | 292,924 | 109,655 | 72.8% |
| State Mine Inspector (Brian Matlock) | 29.2258 | 10.1954 | 0.3135 | 265,989 | 92,252 | 74.2% |
| Corporation Commission (seat pairing 1) (Clara Pratte) | 0.2609 | 14.1703 | 0.0 | 365,817 | 168,256 | 68.5% |
| Corporation Commission (seat pairing 2) (Jonathon Hill) | 5.0729 | 11.1236 | 0.0094 | 287,164 | 159,827 | 64.2% |

## Top-ten counties, Governor

| Rank | County | Votes removed |
|---|---|---|
| 1 | Maricopa | 337,226 |
| 2 | Pima | 78,293 |
| 3 | Pinal | 30,902 |
| 4 | Yavapai | 19,371 |
| 5 | Coconino | 10,890 |
| 6 | Mohave | 9,635 |
| 7 | Yuma | 9,230 |
| 8 | Cochise | 8,130 |
| 9 | Navajo | 3,467 |
| 10 | Santa Cruz | 2,653 |

Top-ten total: **509,797** of 514,807. Top-ten lists for every race are on each race's county page and in [`master/AZ_top10_all_races.csv`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/master/AZ_top10_all_races.csv).

## County pages

- [Full Reversal: Governor counties](Full-Reversal-Governor-Counties)
- [Full Reversal: Secretary of State counties](Full-Reversal-Secretary-of-State-Counties)
- [Full Reversal: Attorney General counties](Full-Reversal-Attorney-General-Counties)
- [Full Reversal: State Treasurer counties](Full-Reversal-Treasurer-Counties)
- [Full Reversal: Superintendent of Public Instruction counties](Full-Reversal-Superintendent-Counties)
- [Full Reversal: State Mine Inspector counties](Full-Reversal-Mine-Inspector-Counties)
- [Full Reversal: Corporation Commission counties](Full-Reversal-Corporation-Commission-Counties)

## Verification

Pass A and pass B agree on **5,055 of 5,055** checks, with **0 mismatches**. Both passes cover all 15 counties and every race. Pass A uses pandas and numpy. Pass B is written separately, using exact fractions and different source routes and readers. See [Methodology](Methodology-What-the-Analyst-Did.md).

## Sensitivity: the change-form Surplus Equation

Arizona's change-form Surplus Equation is still a review draft. It uses surplus = ΔS (2022→2026) in counties where Dem registration fell, against a fit with m = -1.3877 and b = 4.6332 (R² 0.0052). Applied to Governor only, it removes **147,473** votes. Under it, Hobbs still wins, by +45,485. That makes it a much smaller measure than the level form above. The master tables use the level form, the same as the sister repos. Table: [`data/AZ_change_form_surplus_equation_governor.csv`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/data/AZ_change_form_surplus_equation_governor.csv).

## Data files

- [Combined master, all races](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/master/AZ_all_races_full_reversal_master.csv)
- [Statewide summary by race](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/master/AZ_statewide_summary_by_race.csv)
- [Written report](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/AZ_full_reversal_summary_report.md)
- [All files](https://github.com/mbenson8989/Arizona-Reverse-Analysis)

## Note on cast vote records

Cast vote record (CVR) access may be blocked or limited in Arizona. This analysis uses only published county totals and registration. It cannot test individual ballots.

---
*Source: Arizona Secretary of State (2026 certified canvass, county results, voter registration reports). Analysis by the analyst. Method shared with the Texas, Nebraska, Kansas and Iowa reverse analyses. See also the [Cedar Audit](https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit).*
