"""Write master CSVs from the verified pass A results (run only after compare.py reports 0 mismatches)."""
import json, csv, os
ROOT='/workspace/az-reverse/'; OUT=ROOT+'repo/'
cmp_=json.load(open(ROOT+'verification/compare.json')); assert cmp_['mismatches']==0
A=json.load(open(ROOT+'verification/passA.json'))
os.makedirs(OUT+'master',exist_ok=True); os.makedirs(OUT+'data',exist_ok=True)
INFO={'governor':('Governor','Katie Hobbs / John Giles','Andy Biggs / Sine Kerr','governor'),
 'secretary_of_state':('Secretary of State','Adrian Fontes','Alexander Kolodin','secretary_of_state'),
 'attorney_general':('Attorney General','Kris Mayes','Warren Petersen','attorney_general'),
 'treasurer':('State Treasurer','Nick Mansour','Elijah Norton','treasurer'),
 'superintendent':('Superintendent of Public Instruction','Teresa Leyba Ruiz','Kimberly Yee','superintendent'),
 'mine_inspector':('State Mine Inspector','Brian Matlock','Walter "Les" Presmyk','mine_inspector'),
 'corp_comm_pratte':('Corporation Commission (seat pairing 1)','Clara Pratte','Kevin Thompson','corporation_commission'),
 'corp_comm_hill':('Corporation Commission (seat pairing 2)','Jonathon Hill','Ralph Heap','corporation_commission')}
C=list(A['races']['governor']['counties'])
popord=sorted(C,key=lambda c:-A['races']['governor']['counties'][c]['pop'])
H=['Race','Dem candidate','Rep candidate','Pop rank','County','Population (Census V2025)','Ballots cast (SOS, certified)','Dem active registered (SOS Nov 2026, G.E. row)',
 'Total active registered (SOS Nov 2026, G.E. row)','Dem registration share D %','Dem candidate votes','Rep candidate votes','All votes in race','Dem share of ballots S %',
 'Gap G = S - D, pts','Arizona line expected gap m(D/100)+b, pts','Residual from Arizona line, pts','Arizona offset b, pts','Residual + offset, pts (before zeroing)',
 'Zeroed (negative)','Removal, pts','Removal votes (exact)','Removal votes (rounded)','Removal from offset, votes','Removal from county residual, votes',
 'Dem votes, injection off','Rep votes, injection off','Dem votes, removed only','All votes in race, removed only','Dem % of race (actual)','Rep % of race (actual)',
 'Dem % of race, injection off','Rep % of race, injection off','County winner (actual)','County winner, injection off','Flips D to R']
def row(k,c,i):
    r=A['races'][k]['counties'][c]; n,d,rp,_=INFO[k]; f=lambda x:round(x,6)
    return [n,d,rp,i,c,r['pop'],r['ballots'],r['regdem'],r['regtot'],f(r['D']),r['dem'],r['rep'],r['race_total'],f(r['S']),f(r['G']),f(r['line']),f(r['resid']),r['b'],
            f(r['resid_plus_b']),'Yes' if r['zeroed'] else 'No',f(r['removal_pts']),f(r['removal_exact']),r['removal'],f(r['from_offset']),f(r['from_resid']),
            r['dem_off'],r['rep_off'],r['dem_ro'],r['total_ro'],f(r['dem_pct']),f(r['rep_pct']),f(r['dem_pct_off']),f(r['rep_pct_off']),r['winner'],r['winner_off'],'Yes' if r['flips'] else 'No']
allrows=[]; files={}
for k in A['races']:
    fk=INFO[k][3]; fn=f'master/AZ_{fk}_full_reversal_master_15_counties.csv'
    rows=[row(k,c,i) for i,c in enumerate(popord,1)]; allrows+=rows; files.setdefault(fn,[]).extend(rows)
for fn,rows in files.items():
    with open(OUT+fn,'w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows(rows)
with open(OUT+'master/AZ_all_races_full_reversal_master.csv','w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows(allrows)
# top ten per race
TT={}
for k in A['races']:
    rs=A['races'][k]['counties']; top=sorted(C,key=lambda c:-rs[c]['removal'])[:10]; TT[k]=top
    fk=INFO[k][3]+('' if not k.startswith('corp') else '_'+k.split('_')[-1])
    with open(OUT+f'master/AZ_{fk}_top10_removals.csv','w',newline='') as f:
        w=csv.writer(f); n,d,rp,_=INFO[k]
        w.writerow(['Rank','County','Population','Ballots cast',f'{d} (D) votes',f'{rp} (R) votes','Removal, pts','Removal votes (injected, hypothesis)',f'{d} votes, injection off',f'{rp} votes, injection off','County winner, injection off'])
        for i,c in enumerate(top,1):
            r=rs[c]; w.writerow([i,c,r['pop'],r['ballots'],r['dem'],r['rep'],round(r['removal_pts'],2),r['removal'],r['dem_off'],r['rep_off'],r['winner_off']])
with open(OUT+'master/AZ_top10_all_races.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Race','Measured Democrat','Rank','County','Removal_votes'])
    for k,top in TT.items():
        for i,c in enumerate(top,1): w.writerow([INFO[k][0],INFO[k][1],i,c,A['races'][k]['counties'][c]['removal']])
# statewide summary
with open(OUT+'master/AZ_statewide_summary_by_race.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Race','Dem candidate','Rep candidate','Multiplier m','Offset b','R2','Dem votes','Rep votes','All votes','Margin (D-R)','Margin pts (share of all votes in race)',
       'Votes removed (sum of 15 counties)','Removal from offset, votes','Removal from county residuals, votes','Offset share of removal %','Counties zeroed',
       'Dem votes, injection off','Rep votes, injection off','Margin, injection off (moved D to R)','Margin pts, injection off','Margin, removed only (not given to R)','Winner actual','Winner, injection off','Winner, removed only','Flips','Counties flipped D to R'])
    for k,v in A['races'].items():
        s=v['statewide']; n,d,rp,_=INFO[k]
        w.writerow([n,d,rp,s['m'],s['b'],round(s['r2_reported'],4),s['dem'],s['rep'],s['race_total'],s['margin'],round(s['margin_pts'],4),s['removal'],round(s['from_offset']),round(s['from_resid']),
            round(s['offset_share_pct'],1),s['zeroed'],s['dem']-s['removal'],s['rep']+s['removal'],s['margin_off'],round(s['margin_off_pts'],4),s['margin_ro'],s['winner'],s['winner_off'],s['winner_ro'],
            'Yes' if s['winner']!=s['winner_off'] else 'No',s['county_flips']])
# corp comm seats
cc=A['corp_comm']
with open(OUT+'master/AZ_corporation_commission_seats.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Candidate','Party','Votes actual','Votes, injection off (Pratte->Thompson, Hill->Heap)','Votes, removed only'])
    P={'Pratte':'DEM','Hill':'DEM','Thompson':'REP','Heap':'REP','Cease':'GRN'}
    for k in ['Pratte','Hill','Thompson','Heap','Cease']: w.writerow([k,P[k],cc['before'][k],cc['after'][k],cc['removed_only'][k]])
# historical / saturation / change form / inputs
with open(OUT+'data/AZ_historical_governor_same_equation.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Cycle','Dem candidate','m','b','R2','County mean G','Counties with G>0','Statewide pooled G','Full-reversal removal (own line)','Removal using the 2026 line','Counties zeroed (own line)','Actual margin D-R','Margin, injection off','Counties with Dem votes > Dem registered'])
    for y,nm in (('2018','David Garcia'),('2022','Katie Hobbs'),('2026','Katie Hobbs')):
        s=A['historical'][y]['statewide']; w.writerow([y,nm,s['m'],s['b'],round(s['r2'],4),round(s['mean_G'],4),s['pos_G'],round(s['pooled_G'],4),s['removal_own'],s['removal_2026line'],s['zeroed_own'],s['margin'],s['margin_off'],s['dem_gt_regdem']])
with open(OUT+'data/AZ_governor_2018_2022_2026_inputs.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['County']+[f'{k} {y}' for y in ('2018','2022','2026') for k in ('Ballots','Dem votes','Rep votes','Dem active reg','Total active reg','D %','S %','G pts')]+['dG 2018-2022','dG 2022-2026'])
    for c in popord:
        rr=[c]
        for y in ('2018','2022','2026'):
            r=A['historical'][y]['counties'][c]; rr+=[r['ballots'],r['dem'],r['rep'],r['regdem'],r['regtot'],round(r['D'],6),round(r['S'],6),round(r['G'],6)]
        rr+=[round(A['dG'][c]['dG_18_22'],6),round(A['dG'][c]['dG_22_26'],6)]; w.writerow(rr)
with open(OUT+'data/AZ_saturation_check_governor.csv','w',newline='') as f:
    w=csv.writer(f); s0=A['saturation']; ks=list(next(iter(s0.values())).keys()); w.writerow(['Group']+ks)
    for g,v in s0.items(): w.writerow([g]+[round(v[k],6) if isinstance(v[k],float) else v[k] for k in ks])
with open(OUT+'data/AZ_change_form_surplus_equation_governor.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['County','Dem registration fell 2022-2026','Surplus = dS (S2026 - S2022), pts','Removal pts = surplus + 1.3863(D/100)','Removal votes'])
    for c in popord:
        r=A['change_form']['counties'][c]; w.writerow([c,'Yes' if r['loss'] else 'No',round(r['dS'],6),round(r['removal_pts'],6),r['removal']])
print(sorted(os.listdir(OUT+'master')),sorted(os.listdir(OUT+'data')))
