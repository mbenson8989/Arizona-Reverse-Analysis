# Methodology: What the Analyst Did

> **2026 data are official.** The Arizona state canvass was certified Nov 23, 2026. All county figures come from the Arizona Secretary of State. This is a hypothesis analysis: it shows what the results would be if the measured gap were removed. It does not prove that anything happened.

The analyst followed the same pipeline as the Texas, Nebraska, Kansas and Iowa reverse analyses. Arizona publishes party registration by county, so it is used directly. No stand-in is needed.

## (a) County-level measurement

For each of the 15 counties and each race:

- **D** = Democratic active registration ÷ total active registration × 100. This uses the SOS November 2026 registration report, G.E. row.
- **S** = the Democrat's votes ÷ total ballots cast × 100. Ballots cast come from the certified 2026 state canvass.
- **Gap G = S − D**, in points.

## (b) The Arizona line

The analyst fits G = m·(D/100) + b across the 15 counties by ordinary least squares, unweighted. The Governor race uses Arizona's locked 2026 constants, m = 24.2672 and b = 14.4575. Every other race uses its own fit to the same counties.

## (c) Residual plus offset

Each county's **residual** is G minus the line's expected gap. The removal is the residual plus Arizona's **offset b**:

> removal pts = max(0, residual + b) = max(0, G − m·D/100)

A negative value is set to zero ("zeroed").

## (d) Converting to votes

removal votes = removal pts ÷ 100 × ballots cast, rounded half up, county by county.

## (e) Summation

The 15 county removals are added up for each race. Races are **not** added to each other, because the same voters cast them all.

## (f) Removal

- **Injection off** (primary): the county removal moves from the Democrat to the Republican.
- **Removed only** (alternative): the removal is deleted.

Each county's winner and the statewide winner are recomputed under both.

## (g) Corporation Commission

This is a vote-for-2 race. Each Democrat is measured separately and paired with one Republican: Pratte with Thompson, Hill with Heap. The top two seats are recomputed.

## (h) Sources and certification

- The county results came from the official SOS results API. It reports isOfficialResults = true, as of 4:14 PM CT on Nov 23, 2026 (2026-11-23T22:14:34Z).
- The signed state canvass PDF was read cell by cell. Every candidate count in every county matches the API.
- The one difference is Mohave ballots cast: the canvass has 79,836 and the API 79,840. The analyst uses the certified canvass, for a statewide total of 2,608,915.
- Prior cycles (2018, 2022) come from the signed SOS canvasses and SOS registration reports. County population comes from the Census V2025 estimates.

## (i) The double-verification rule

Two independent passes are run over all 15 counties and every race. Nothing ships unless both are clean on the final scripts.

- **Pass A** uses pandas and numpy. It reads the county result files, the registration CSVs, and the canvass PDFs through page OCR.
- **Pass B** uses Python standard-library exact fractions. It reads the per-race breakdown files, the registration PDFs through pdftotext, and the canvass PDFs through a separate row and cell OCR reader. A row is accepted only if its 15 counties sum to the printed TOTAL.
- A comparison script then checks every number and label: integers and text exactly, decimals to 1e-9.

**Result:** 5,055 checks, 0 mismatches.

## Limits

- This is a hypothesis. The equation measures how far each county's Democratic vote share sits above its Democratic registration share. It does not show why.
- Cast vote record (CVR) access may be blocked or limited in Arizona, so ballot-level checks were not possible.
- Scripts: [`scripts/`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/tree/main/scripts). Verification output: [`verification/`](https://github.com/mbenson8989/Arizona-Reverse-Analysis/tree/main/verification).

---
*Source: Arizona Secretary of State (2026 certified canvass, county results, voter registration reports). Analysis by the analyst. Method shared with the Texas, Nebraska, Kansas and Iowa reverse analyses. See also the [Cedar Audit](https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit).*
