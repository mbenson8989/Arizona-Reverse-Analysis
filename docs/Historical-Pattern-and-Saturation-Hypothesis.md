# Historical Pattern and Saturation Hypothesis

> **2026 data are official.** The Arizona state canvass was certified Nov 23, 2026. All county figures come from the Arizona Secretary of State. This is a hypothesis analysis: it shows what the results would be if the measured gap were removed. It does not prove that anything happened.

**This section is a hypothesis, not a finding.** The same level equation is fitted to each prior Governor race, using that cycle's own registration and ballots. Each cycle is shown on its own.

| Cycle | Democrat | m | b | Statewide gap | Removal (own line) | Actual margin | Margin, injection off | Counties zeroed | Counties with Dem votes > registered Dems |
|---|---|---|---|---|---|---|---|---|---|
| 2018 | David Garcia | 5.896 | 2.1101 | 10.27 pts | 208,991 | −336,522 | −754,504 | 6 | 1 |
| 2022 | Katie Hobbs | 16.818 | 8.3786 | 19.02 pts | 361,485 | +17,117 | −705,853 | 0 | 2 |
| 2026 | Katie Hobbs | 24.2672 | 14.4575 | 26.66 pts | 514,807 | +340,431 | −689,183 | 0 | 8 |

**What the pattern shows:**

- The offset grew each cycle: 2.1101 → 8.3786 → 14.4575.
- The statewide gap grew from 10.27 to 19.02 to 26.66 points.
- The county change in gap averaged +9.43 pts from 2018 to 2022 and +7.55 pts from 2022 to 2026. It was positive in 15 of 15 and 15 of 15 counties.
- The number of counties where the Democrat got more votes than there were registered Democrats went 1 → 2 → 8.

Under the hypothesis, that is a rising pattern. Other explanations, such as independent and Republican crossover voting, would also produce it. Table: [`data/AZ_historical_governor_same_equation.csv`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/data/AZ_historical_governor_same_equation.csv).

## CD3-style saturation theory: does it apply?

**The congressional-district part does not apply to Arizona at county level.** Maricopa and Pima are each split across several congressional districts, so no county stands in for one district. The analyst did not build a district-level version.

The saturation part was tested the Iowa way: counties are split into thirds by 2022 Democratic registration share.

| Group | Counties | Dem votes 2022 → 2026 | Change | Dem registrants change | Share of removal 2022 → 2026 |
|---|---|---|---|---|---|
| High Dem registration (baseline) | Apache, Santa Cruz, Coconino, Pima, Navajo | 320,308 → 349,304 | +9.1% | -4.9% | 19.1% → 18.8% |
| Middle | Greenlee, Yuma, Maricopa, Cochise, Pinal | 890,491 → 1,005,259 | +12.9% | -0.9% | 74.2% → 74.9% |
| Low Dem registration | Gila, Graham, Yavapai, La Paz, Mohave | 77,092 → 80,261 | +4.1% | -9.4% | 6.7% → 6.3% |

The high-registration group's share of the removal stayed flat, at 19.1% then 18.8%. The correlation between 2022 Democratic registration and Democratic vote growth is 0.0005, effectively zero. **The saturation pattern is not supported in Arizona's county data.** The analyst reports this plainly rather than forcing the theory to fit. Table: [`data/AZ_saturation_check_governor.csv`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/blob/main/data/AZ_saturation_check_governor.csv).

---
*Source: Arizona Secretary of State (2026 certified canvass, county results, voter registration reports). Analysis by the analyst. Method shared with the Texas, Nebraska, Kansas and Iowa reverse analyses. See also the [Cedar Audit](https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit).*
