import csv, json, os, glob
R='/workspace/az-reverse/'; REPO=R+'repo/'; WK=R+'wiki-build/'
os.makedirs(WK,exist_ok=True); os.makedirs(REPO+'docs',exist_ok=True)
GH='https://github.com/mbenson8989/Arizona-Reverse-Analysis'; RAW='https://raw.githubusercontent.com/mbenson8989/Arizona-Reverse-Analysis/main/'
CEDAR='https://github.com/mbenson8989/Nebraska-Election-Analysis-/wiki/Cedar-Audit'
def rd(p): return list(csv.DictReader(open(REPO+p)))
S=rd('master/AZ_statewide_summary_by_race.csv'); T=rd('master/AZ_top10_all_races.csv')
H=rd('data/AZ_historical_governor_same_equation.csv'); SAT=rd('data/AZ_saturation_check_governor.csv')
SEATS=rd('master/AZ_corporation_commission_seats.csv')
A=json.load(open(R+'verification/passA.json')); CMP=json.load(open(R+'verification/compare.json'))
cf=A['change_form']; corr=A['saturation_corr_D22_demgrowth']; dg=A['dG_summary']
n=lambda x:f"{int(round(float(x))):,}"; sg=lambda x:("+" if int(x)>0 else "−")+f"{abs(int(x)):,}"
g=S[0]
BANNER=("> **2026 data are official.** The Arizona state canvass was certified Nov 23, 2026. All county figures come from the Arizona Secretary of State. "
        "This is a hypothesis analysis: it shows what the results would be if the measured gap were removed. It does not prove that anything happened.\n")
FOOT=(f"\n---\n*Source: Arizona Secretary of State (2026 certified canvass, county results, voter registration reports). Analysis by the analyst. "
      f"Method shared with the Texas, Nebraska, Kansas and Iowa reverse analyses. See also the [Cedar Audit]({CEDAR}).*\n")
SLUG={'Governor':'Governor','Secretary of State':'Secretary-of-State','Attorney General':'Attorney-General','State Treasurer':'Treasurer',
 'Superintendent of Public Instruction':'Superintendent','State Mine Inspector':'Mine-Inspector'}
def race_table():
    o="| Race | Democrat measured | Votes removed | Margin actual (D−R) | Margin, injection off | Margin, removed only | Flips? |\n|---|---|---|---|---|---|---|\n"
    for r in S:
        o+=f"| {r['Race']} | {r['Dem candidate']} | **{n(r['Votes removed (sum of 15 counties)'])}** | {sg(r['Margin (D-R)'])} ({float(r['Margin pts (share of all votes in race)']):+.2f} pts) | {sg(r['Margin, injection off (moved D to R)'])} ({float(r['Margin pts, injection off']):+.2f} pts) | {sg(r['Margin, removed only (not given to R)'])} | {'Yes, D → R' if r['Flips']=='Yes' else 'No'} |\n"
    return o
def const_table():
    o="| Race | m | b (offset) | R² | Removal from offset | Removal from residuals | Offset share |\n|---|---|---|---|---|---|---|\n"
    for r in S: o+=f"| {r['Race']} ({r['Dem candidate']}) | {r['Multiplier m']} | {r['Offset b']} | {r['R2']} | {n(r['Removal from offset, votes'])} | {n(r['Removal from county residuals, votes'])} | {r['Offset share of removal %']}% |\n"
    return o
def top10(race,dem):
    rows=[t for t in T if t['Race']==race and t['Measured Democrat']==dem]
    o="| Rank | County | Votes removed |\n|---|---|---|\n"+"".join(f"| {t['Rank']} | {t['County']} | {n(t['Removal_votes'])} |\n" for t in rows)
    return o, sum(int(t['Removal_votes']) for t in rows)
GRAPH=sorted(os.path.basename(p) for p in glob.glob(REPO+'graphics/*.png'))
ver=f"Pass A and pass B agree on **{CMP['total_checks']:,} of {CMP['total_checks']:,}** checks, with **{CMP['mismatches']} mismatches**."
# ---------- Full analysis
fa="# Arizona 2026 Full Reversal Analysis\n\n"+BANNER+"""
**When you remove the injection equation / share injection, this is what happens:** every statewide partisan race on the 2026 Arizona ballot flips from the Democrat to the Republican.

## Results by race

Each race is measured on its own. The same voters cast all of these races, so the totals are **never added together**.

"""+race_table()+f"""
*Injection off* moves the removed votes from the Democrat to the Republican, county by county (the race total stays the same). *Removed only* deletes them without giving them to anyone. Both flip every race.

### Corporation Commission (vote for 2)

Each Democrat is measured separately. Clara Pratte is paired with Kevin Thompson and Jonathon Hill with Ralph Heap (by ballot order within party). The top two win.

| Candidate | Party | Votes actual | Injection off | Removed only |
|---|---|---|---|---|
"""+"".join(f"| {s['Candidate']} | {s['Party']} | {n(s['Votes actual'])} | {n(s['Votes, injection off (Pratte->Thompson, Hill->Heap)'])} | {n(s['Votes, removed only'])} |\n" for s in SEATS)+"""
The actual winners are Pratte and Hill. With the injection removed, under either version, the seats go to Thompson and Heap.

## Arizona constants

The Governor race uses Arizona's own locked 2026 line, **gap = 24.2672 × (D/100) + 14.4575**. The offset is **b = 14.4575 points**. Each other race uses its own fit to the same 15 counties, rounded to 4 decimals. That is the Kansas, Texas and Iowa convention. No other state's constants or denominators are used.

"""+const_table()+"""
## Top-ten counties, Governor

"""+top10('Governor',g['Dem candidate'])[0]+f"\nTop-ten total: **{top10('Governor',g['Dem candidate'])[1]:,}** of {n(g['Votes removed (sum of 15 counties)'])}. Top-ten lists for every race are on each race's county page and in [`master/AZ_top10_all_races.csv`]({GH}/blob/main/master/AZ_top10_all_races.csv).\n\n## County pages\n\n"
for r in S[:6]: fa+=f"- [Full Reversal: {r['Race']} counties](Full-Reversal-{SLUG[r['Race']]}-Counties)\n"
fa+="- [Full Reversal: Corporation Commission counties](Full-Reversal-Corporation-Commission-Counties)\n\n"
fa+=f"""## Verification

{ver} Both passes cover all 15 counties and every race. Pass A uses pandas and numpy. Pass B is written separately, using exact fractions and different source routes and readers. See [Methodology](Methodology-What-the-Analyst-Did).

## Sensitivity: the change-form Surplus Equation

Arizona's change-form Surplus Equation is still a review draft. It uses surplus = ΔS (2022→2026) in counties where Dem registration fell, against a fit with m = {cf['fit_m']:.4f} and b = {cf['fit_b']:.4f} (R² {cf['r2']:.4f}). Applied to Governor only, it removes **{cf['removal']:,}** votes. Under it, Hobbs still wins, by {cf['margin_off']:+,}. That makes it a much smaller measure than the level form above. The master tables use the level form, the same as the sister repos. Table: [`data/AZ_change_form_surplus_equation_governor.csv`]({GH}/blob/main/data/AZ_change_form_surplus_equation_governor.csv).

## Data files

- [Combined master, all races]({GH}/blob/main/master/AZ_all_races_full_reversal_master.csv)
- [Statewide summary by race]({GH}/blob/main/master/AZ_statewide_summary_by_race.csv)
- [Written report]({GH}/blob/main/AZ_full_reversal_summary_report.md)
- [All files]({GH})

## Note on cast vote records

Cast vote record (CVR) access may be blocked or limited in Arizona. This analysis uses only published county totals and registration. It cannot test individual ballots.
"""+FOOT
# ---------- Methodology
me=f"""# Methodology: What the Analyst Did

"""+BANNER+f"""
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
- The one difference is Mohave ballots cast: the canvass has 79,836 and the API 79,840. The analyst uses the certified canvass, for a statewide total of {A['meta']['ballots_total']:,}.
- Prior cycles (2018, 2022) come from the signed SOS canvasses and SOS registration reports. County population comes from the Census V2025 estimates.

## (i) The double-verification rule

Two independent passes are run over all 15 counties and every race. Nothing ships unless both are clean on the final scripts.

- **Pass A** uses pandas and numpy. It reads the county result files, the registration CSVs, and the canvass PDFs through page OCR.
- **Pass B** uses Python standard-library exact fractions. It reads the per-race breakdown files, the registration PDFs through pdftotext, and the canvass PDFs through a separate row and cell OCR reader. A row is accepted only if its 15 counties sum to the printed TOTAL.
- A comparison script then checks every number and label: integers and text exactly, decimals to 1e-9.

**Result:** {CMP['total_checks']:,} checks, {CMP['mismatches']} mismatches.

## Limits

- This is a hypothesis. The equation measures how far each county's Democratic vote share sits above its Democratic registration share. It does not show why.
- Cast vote record (CVR) access may be blocked or limited in Arizona, so ballot-level checks were not possible.
- Scripts: [`scripts/`]({GH}/tree/main/scripts). Verification output: [`verification/`]({GH}/tree/main/verification).
"""+FOOT
# ---------- Historical
h18,h22,h26=H
hi=f"""# Historical Pattern and Saturation Hypothesis

"""+BANNER+f"""
**This section is a hypothesis, not a finding.** The same level equation is fitted to each prior Governor race, using that cycle's own registration and ballots. Each cycle is shown on its own.

| Cycle | Democrat | m | b | Statewide gap | Removal (own line) | Actual margin | Margin, injection off | Counties zeroed | Counties with Dem votes > registered Dems |
|---|---|---|---|---|---|---|---|---|---|
"""+"".join(f"| {r['Cycle']} | {r['Dem candidate']} | {r['m']} | {r['b']} | {float(r['Statewide pooled G']):.2f} pts | {n(r['Full-reversal removal (own line)'])} | {sg(r['Actual margin D-R'])} | {sg(r['Margin, injection off'])} | {r['Counties zeroed (own line)']} | {r['Counties with Dem votes > Dem registered']} |\n" for r in H)+f"""
**What the pattern shows:**

- The offset grew each cycle: {h18['b']} → {h22['b']} → {h26['b']}.
- The statewide gap grew from {float(h18['Statewide pooled G']):.2f} to {float(h22['Statewide pooled G']):.2f} to {float(h26['Statewide pooled G']):.2f} points.
- The county change in gap averaged {dg['dG_18_22']['mean']:+.2f} pts from 2018 to 2022 and {dg['dG_22_26']['mean']:+.2f} pts from 2022 to 2026. It was positive in {dg['dG_18_22']['positive']} of 15 and {dg['dG_22_26']['positive']} of 15 counties.
- The number of counties where the Democrat got more votes than there were registered Democrats went 1 → 2 → 8.

Under the hypothesis, that is a rising pattern. Other explanations, such as independent and Republican crossover voting, would also produce it. Table: [`data/AZ_historical_governor_same_equation.csv`]({GH}/blob/main/data/AZ_historical_governor_same_equation.csv).

## CD3-style saturation theory: does it apply?

**The congressional-district part does not apply to Arizona at county level.** Maricopa and Pima are each split across several congressional districts, so no county stands in for one district. The analyst did not build a district-level version.

The saturation part was tested the Iowa way: counties are split into thirds by 2022 Democratic registration share.

| Group | Counties | Dem votes 2022 → 2026 | Change | Dem registrants change | Share of removal 2022 → 2026 |
|---|---|---|---|---|---|
"""+"".join(f"| {s['Group']} | {s['counties'].replace('|',', ')} | {n(s['dem22'])} → {n(s['dem26'])} | {float(s['dem_chg_pct']):+.1f}% | {float(s['regdem_chg_pct']):+.1f}% | {float(s['removal_share22']):.1f}% → {float(s['removal_share26']):.1f}% |\n" for s in SAT)+f"""
The high-registration group's share of the removal stayed flat, at {float(SAT[0]['removal_share22']):.1f}% then {float(SAT[0]['removal_share26']):.1f}%. The correlation between 2022 Democratic registration and Democratic vote growth is {corr:.4f}, effectively zero. **The saturation pattern is not supported in Arizona's county data.** The analyst reports this plainly rather than forcing the theory to fit. Table: [`data/AZ_saturation_check_governor.csv`]({GH}/blob/main/data/AZ_saturation_check_governor.csv).
"""+FOOT
# ---------- Graphs
gr="# Graphs\n\n"+BANNER+"\n"+"".join(f"### {p[:-4].replace('_',' ')}\n\n![{p}]({RAW}graphics/{p})\n\n[Download]({RAW}graphics/{p})\n\n" for p in GRAPH)+FOOT
# ---------- county pages
def county_page(title,files_rows):
    o=f"# Full Reversal: {title} Counties\n\n"+BANNER+"\n"
    for label,rows,dem,rep in files_rows:
        o+=f"## {label}\n\n| County | Ballots cast | D % reg | {dem} | {rep} | Gap G | Removal pts | Votes removed | {dem.split(' /')[0]} off | {rep.split(' /')[0]} off | Winner off |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
        for r in rows:
            o+=f"| {r['County']} | {n(r['Ballots cast (SOS, certified)'])} | {float(r['Dem registration share D %']):.2f} | {n(r['Dem candidate votes'])} | {n(r['Rep candidate votes'])} | {float(r['Gap G = S - D, pts']):.2f} | {float(r['Removal, pts']):.2f} | **{n(r['Removal votes (rounded)'])}** | {n(r['Dem votes, injection off'])} | {n(r['Rep votes, injection off'])} | {r['County winner, injection off']} |\n"
        o+=f"| **Total** | | | | | | | **{sum(int(r['Removal votes (rounded)']) for r in rows):,}** | | | |\n\n"
        t,tt=top10(rows[0]['Race'],dem); o+=f"**Top ten counties:**\n\n{t}\nTop-ten total: **{tt:,}**\n\n"
    return o+FOOT
pages={}
for f in sorted(glob.glob(REPO+'master/AZ_*_full_reversal_master_15_counties.csv')):
    rows=list(csv.DictReader(open(f))); race=rows[0]['Race']
    if race.startswith('Corporation'):
        grp={}
        for r in rows: grp.setdefault(r['Race'],[]).append(r)
        pages['Full-Reversal-Corporation-Commission-Counties']=county_page('Corporation Commission',[(k,v,v[0]['Dem candidate'],v[0]['Rep candidate']) for k,v in grp.items()])
    else:
        pages[f'Full-Reversal-{SLUG[race]}-Counties']=county_page(race,[(race,rows,rows[0]['Dem candidate'],rows[0]['Rep candidate'])])
home=f"""# Arizona Reverse Analysis (2026)

"""+BANNER+f"""
**When you remove the injection equation / share injection, this is what happens:** every statewide partisan race on Arizona's 2026 ballot flips from Democrat to Republican. In Governor, Hobbs's {sg(g['Margin (D-R)'])} win becomes Biggs by {abs(int(g['Margin, injection off (moved D to R)'])):,}.

![Votes removed by race]({RAW}graphics/8_AZ_total_votes_removed_by_race.png)

## Pages

- [Full Reversal Analysis](Full-Reversal-Analysis)
- [Methodology: What the Analyst Did](Methodology-What-the-Analyst-Did)
- [Historical Pattern and Saturation Hypothesis](Historical-Pattern-and-Saturation-Hypothesis)
- [Graphs](Graphs)
"""+"".join(f"- [{k.replace('-',' ')}]({k})\n" for k in sorted(pages))+f"""
## Verification

{ver}

## Files

- [Repository]({GH})
- [Written report]({GH}/blob/main/AZ_full_reversal_summary_report.md)
- [Cedar Audit]({CEDAR})

Cast vote record (CVR) access may be blocked in Arizona. See [Methodology](Methodology-What-the-Analyst-Did).
"""+FOOT
side="**[Home](Home)**\n\n- [Full Reversal Analysis](Full-Reversal-Analysis)\n- [Methodology](Methodology-What-the-Analyst-Did)\n- [Historical Pattern](Historical-Pattern-and-Saturation-Hypothesis)\n- [Graphs](Graphs)\n\n**County pages**\n\n"+"".join(f"- [{k.replace('Full-Reversal-','').replace('-Counties','').replace('-',' ')}]({k})\n" for k in sorted(pages))+f"\n---\n[Repository]({GH}) · [Cedar Audit]({CEDAR})\n"
pages.update({'Home':home,'_Sidebar':side,'Full-Reversal-Analysis':fa,'Methodology-What-the-Analyst-Did':me,'Historical-Pattern-and-Saturation-Hypothesis':hi,'Graphs':gr})
for k,v in pages.items():
    open(WK+k+'.md','w').write(v)
    if not k.startswith('_') and k!='Home': open(REPO+'docs/'+k+'.md','w').write(v.replace('](Full-Reversal','](Full-Reversal').replace('(Methodology-What-the-Analyst-Did)','(Methodology-What-the-Analyst-Did.md)'))
# report
rep=fa.replace('# Arizona 2026 Full Reversal Analysis','# Arizona 2026 Full Reversal: Summary Report')+"\n\n"+me.split('\n',1)[1]+"\n\n"+hi.split('\n',1)[1]
rep=rep.replace('](Full-Reversal-','](docs/Full-Reversal-').replace('-Counties)','-Counties.md)').replace('(Methodology-What-the-Analyst-Did)','(docs/Methodology-What-the-Analyst-Did.md)')
open(REPO+'AZ_full_reversal_summary_report.md','w').write(rep)
readme=home.replace('# Arizona Reverse Analysis (2026)','# Arizona-Reverse-Analysis')
readme=readme.replace('](Full-Reversal-Analysis)',f']({GH}/wiki/Full-Reversal-Analysis)').replace('](Methodology-What-the-Analyst-Did)',f']({GH}/wiki/Methodology-What-the-Analyst-Did)').replace('](Historical-Pattern-and-Saturation-Hypothesis)',f']({GH}/wiki/Historical-Pattern-and-Saturation-Hypothesis)').replace('](Graphs)',f']({GH}/wiki/Graphs)')
for k in pages:
    if k.startswith('Full-Reversal-') and k.endswith('Counties'): readme=readme.replace(f']({k})',f']({GH}/wiki/{k})')
readme+="\n## Layout\n\n- `master/`: county-by-county master CSV per race, combined master, statewide summary, top-ten lists\n- `data/`: historical, saturation and change-form tables\n- `graphics/`: one graphic per race, the statewide bar chart (one bar per race), Governor top ten\n- `docs/`: copies of the wiki pages\n- `scripts/`: pass A, pass B, comparison, export and graphics scripts\n- `verification/`: both passes' outputs and the comparison\n- `raw/`: source files from the Arizona Secretary of State and Census\n"
open(REPO+'README.md','w').write(readme)
print(sorted(pages))
