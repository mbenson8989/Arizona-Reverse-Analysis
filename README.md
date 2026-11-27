# Arizona-Reverse-Analysis

> **2026 data are official.** The Arizona state canvass was certified Nov 23, 2026. All county figures come from the Arizona Secretary of State. This is a hypothesis analysis: it shows what the results would be if the measured gap were removed. It does not prove that anything happened.

**When you remove the injection equation / share injection, this is what happens:** every statewide partisan race on Arizona's 2026 ballot flips from Democrat to Republican. In Governor, Hobbs's +340,431 win becomes Biggs by 689,183.

![Votes removed by race](https://raw.githubusercontent.com/mbenson8989/Arizona-Reverse-Analysis/main/graphics/8_AZ_total_votes_removed_by_race.png)

## Pages

- [Full Reversal Analysis](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Analysis)
- [Methodology: What the Analyst Did](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Methodology-What-the-Analyst-Did)
- [Historical Pattern and Saturation Hypothesis](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Historical-Pattern-and-Saturation-Hypothesis)
- [Graphs](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Graphs)
- [Full Reversal Attorney General Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Attorney-General-Counties)
- [Full Reversal Corporation Commission Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Corporation-Commission-Counties)
- [Full Reversal Governor Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Governor-Counties)
- [Full Reversal Mine Inspector Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Mine-Inspector-Counties)
- [Full Reversal Secretary of State Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Secretary-of-State-Counties)
- [Full Reversal Superintendent Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Superintendent-Counties)
- [Full Reversal Treasurer Counties](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Full-Reversal-Treasurer-Counties)

## Verification

Pass A and pass B agree on **5,055 of 5,055** checks, with **0 mismatches**.

## Files

- [Repository](https://github.com/mbenson8989/Arizona-Reverse-Analysis)
- [Written report](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/AZ_full_reversal_summary_report.md)
- [Cedar Audit](https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit)

Cast vote record (CVR) access may be blocked in Arizona. See [Methodology](https://github.com/mbenson8989/Arizona-Reverse-Analysis/wiki/Methodology-What-the-Analyst-Did).

---
*Source: Arizona Secretary of State (2026 certified canvass, county results, voter registration reports). Analysis by the analyst. Method shared with the Texas, Nebraska, Kansas and Iowa reverse analyses. See also the [Cedar Audit](https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit).*

## Layout

- `master/`: county-by-county master CSV per race, combined master, statewide summary, top-ten lists
- `data/`: historical, saturation and change-form tables
- `graphics/`: one graphic per race, the statewide bar chart (one bar per race), Governor top ten
- `docs/`: copies of the wiki pages
- `scripts/`: pass A, pass B, comparison, export and graphics scripts
- `verification/`: both passes' outputs and the comparison
- `raw/`: source files from the Arizona Secretary of State and Census
