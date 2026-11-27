"""PASS A: pandas/numpy float64.
Sources: 2026 per-county API JSON files (raw/2026_20261127/counties/*.json); registration CSVs; 2022 canvass via pdfplumber word
positions; 2018 canvass (scanned) via tesseract OCR at 300 dpi --psm 6; census CSV via pandas."""
import json, re, subprocess, os, tempfile, math
import numpy as np, pandas as pd, pdfplumber
ROOT='/workspace/az-reverse/'; RAW=ROOT+'raw/'
C=['Apache','Cochise','Coconino','Gila','Graham','Greenlee','La Paz','Maricopa','Mohave','Navajo','Pima','Pinal','Santa Cruz','Yavapai','Yuma']
RACES=[('governor','Governor and Lieutenant Governor','Hobbs','Biggs'),('secretary_of_state','Secretary of State','Fontes','Kolodin'),
 ('attorney_general','Attorney General','Mayes','Petersen'),('treasurer','State Treasurer','Mansour','Norton'),
 ('superintendent','Superintendent of Public Instruction','Leyba Ruiz','Yee'),('mine_inspector','State Mine Inspector','Matlock','Presmyk'),
 ('corp_comm_pratte','Corporation Commissioner','Pratte','Thompson'),('corp_comm_hill','Corporation Commissioner','Hill','Heap')]
LOCKED={'governor':(24.2672,14.4575)}
def rhu(x): return int(math.floor(x+0.5))
num=lambda s:int(s.replace(',',''))
# ---------- registration CSVs
def reg_csv(fn,tag):
    rows=[r for r in __import__('csv').reader(open(fn,encoding='latin-1'))]; hdr=None; cur=None; out={}
    for r in rows:
        if r and r[0]=='County': hdr=r; continue
        if hdr is None: continue
        if r and r[0].startswith('Total'): cur='TOTAL'
        elif r and r[0] in C: cur=r[0]
        if len(r)>3 and r[3].strip()==tag and cur and cur not in out:
            h=[x for x in hdr[4:] if x.strip()]; v=[num(x) for x in r[4:] if x.strip()]
            out[cur]=dict(zip(h,v))
            if cur=='TOTAL': break
    assert set(C)<=set(out),(fn,sorted(out))
    return out
REG={2018:reg_csv(RAW+'registration/State_Voter_Registration_2018_General_2018-10-01.csv','G.E. 2018'),
     2022:reg_csv(RAW+'registration/State_Voter_Registration_2022_General.csv','G.E. 2022'),
     2026:reg_csv(RAW+'registration/State-Voter-Registration-November-2026.csv','GE 2026')}
for y,r in REG.items():
    for c in C: assert sum(v for k,v in r[c].items() if k!='Total')==r[c]['Total'],(y,c)
# ---------- census
cen=pd.read_csv(RAW+'census/co-est2025-alldata_arizona.csv',encoding='latin-1')
POP={row.CTYNAME.replace(' County',''):int(row.POPESTIMATE2025) for row in cen.itertuples() if row.COUNTY!=0}
# ---------- 2026 per-county JSON
J={}
for c in C:
    d=json.load(open(RAW+f"2026_20261127/counties/{c.lower().replace(' ','-')}-county-az.json"))
    assert d['election']['isOfficialResults'] is True
    J[c]=d
def opts(c,ballot):
    b=[x for x in J[c]['ballotItems'] if x['name'][0]['text']==ballot]; assert len(b)==1
    o=b[0]['summaryResults']['ballotOptions']; assert sum(x['voteCount'] for x in o)==b[0]['voteTotal']
    return o,b[0]['voteTotal']
def pick(o,key):
    v=[x['voteCount'] for x in o if key in x['name'][0]['text'] and not x['isWriteIn']]; assert len(v)==1,(key,v); return v[0]
BAL_API={c:int(J[c]['election']['ballotsCast']) for c in C}
# ---------- certified 2026 state canvass (signed Nov 23, 2026; scanned) via tesseract 300 dpi --psm 6, pages 1, 3, 4
td26=tempfile.mkdtemp()
for pg in (1,3,4): subprocess.run(['pdftoppm','-r','300','-png','-f',str(pg),'-l',str(pg),RAW+'2026_canvass/2026-GE-Canvass-Signed.pdf',td26+f'/c{pg}'],check=True)
CTXT=''.join(subprocess.run(['tesseract',os.path.join(td26,f),'-','--psm','6'],capture_output=True,text=True).stdout for f in sorted(os.listdir(td26)))
def canv_row(key,total=None):
    for l in CTXT.split('\n'):
        if key in l:
            n=[num(x) for x in re.findall(r'\d{1,3}(?:,\d{3})+|\d+',l.split(key,1)[1])][-16:]
            if len(n)==16 and sum(n[:15])==n[15] and (total is None or n[15]==total): return dict(zip(C+['TOTAL'],n))
    raise AssertionError(('canvass row not found',key))
BALC=canv_row('Total Ballots Cast')
BAL26={c:BALC[c] for c in C}   # certified canvass ballots are used for S
CANVASS_DIFFS=[(c,'ballots_cast',BAL_API[c],BALC[c]) for c in C if BAL_API[c]!=BALC[c]]
# ---------- 2022 canvass (pdfplumber words)
pdf=pdfplumber.open(RAW+'2022/2022dec05_general_election_canvass_web.pdf')
NM={'Apache':'Apache','Cochise':'Cochise','Coconino':'Coconino','Gila':'Gila','Graham':'Graham','Greenlee':'Greenlee','Paz':'La Paz','Maricopa':'Maricopa','Mohave':'Mohave','Navajo':'Navajo','Pima':'Pima','Pinal':'Pinal','Cruz':'Santa Cruz','Yavapai':'Yavapai','Yuma':'Yuma','TOTAL':'TOTAL'}
def lines(pg):
    W=pg.extract_words(); cols={NM[w['text']]:w['x1'] for w in W if 60<w['top']<68 and w['text'] in NM}; assert len(cols)==16
    L={}
    for w in W: L.setdefault(round(w['top']),[]).append(w)
    return cols,L
def vals(ws,cols):
    v={}
    for w in ws:
        if re.fullmatch(r'[\d,]+',w['text']) and w['x0']>150:
            k=min(cols,key=lambda k:abs(cols[k]-w['x1'])); assert abs(cols[k]-w['x1'])<6; v[k]=num(w['text'])
    return v
lab=lambda ws:' '.join(w['text'] for w in sorted(ws,key=lambda w:w['x0']) if w['x0']<150)
cols,L=lines(pdf.pages[0]); B22=[vals(L[t],cols) for t in L if lab(L[t])=='Total Ballots Cast'][0]
G22={}
for pg in pdf.pages:
    cols,L=lines(pg)
    for t in sorted(L):
        l=lab(L[t])
        if l.startswith('(DEM) Katie Hobbs'): G22['dem']=vals(L[t],cols)
        if l.startswith('(REP) Kari Lake'): G22['rep']=vals(L[t],cols)
    if len(G22)==2: break
for v in (B22,G22['dem'],G22['rep']): assert len(v)==16 and sum(v[c] for c in C)==v['TOTAL']
# ---------- 2018 canvass OCR (300 dpi, psm 6)
td=tempfile.mkdtemp()
subprocess.run(['pdftoppm','-r','300','-png','-f','1','-l','2',RAW+'2018/2018_1203_signed_official_statewide_canvass.pdf',td+'/p'],check=True)
ocr=''.join(subprocess.run(['tesseract',os.path.join(td,f),'-','--psm','6'],capture_output=True,text=True).stdout for f in sorted(os.listdir(td)))
def ocr_row(key):
    l=[x for x in ocr.split('\n') if key in x]; assert len(l)>=1,key
    n=[num(x) for x in re.findall(r'\d{1,3}(?:,\d{3})+|\d+',l[0].split(key,1)[1])][-16:]
    assert len(n)==16 and sum(n[:15])==n[15],(key,n); return dict(zip(C+['TOTAL'],n))
B18=ocr_row('Total Ballots Cast'); D18=ocr_row('David Garcia'); R18=ocr_row('Doug Ducey')
assert (B18['TOTAL'],D18['TOTAL'],R18['TOTAL'])==(2409910,994341,1330863)
# ---------- reversal
def fit(x,y):
    m,b=np.polyfit(np.asarray(x,float),np.asarray(y,float),1); yh=m*np.asarray(x)+b
    r2=1-((np.asarray(y)-yh)**2).sum()/((np.asarray(y)-np.mean(y))**2).sum(); return float(m),float(b),float(r2)
D26={c:REG[2026][c]['Democratic']/REG[2026][c]['Total']*100 for c in C}
out={'races':{},'meta':{}}
_st=json.load(open(RAW+'2026_20261127/state.json'))
for key,ballot,dk,rk in RACES:
    rows={}
    _so=[x for x in _st['ballotItems'] if x['name'][0]['text']==ballot][0]['summaryResults']['ballotOptions']
    cd,cr=canv_row(dk,pick(_so,dk)),canv_row(rk,pick(_so,rk))
    for c in C:
        o,tot=opts(c,ballot); dv,rv=pick(o,dk),pick(o,rk)
        if cd[c]!=dv: CANVASS_DIFFS.append((c,key+':dem',dv,cd[c]))
        if cr[c]!=rv: CANVASS_DIFFS.append((c,key+':rep',rv,cr[c]))
        S=dv/BAL26[c]*100; rows[c]=dict(pop=POP[c],ballots=BAL26[c],ballots_api=BAL_API[c],canvass_dem=cd[c],canvass_rep=cr[c],regdem=REG[2026][c]['Democratic'],regtot=REG[2026][c]['Total'],D=D26[c],
            dem=dv,rep=rv,race_total=tot,S=S,G=S-D26[c])
    mf,bf,r2=fit([rows[c]['D']/100 for c in C],[rows[c]['G'] for c in C])
    m,b=LOCKED.get(key,(round(mf,4),round(bf,4)))
    for c in C:
        r=rows[c]; r['line']=m*r['D']/100+b; r['resid']=r['G']-r['line']; r['b']=b; r['resid_plus_b']=r['resid']+b
        r['zeroed']=int(r['resid_plus_b']<0); r['removal_pts']=max(0.0,r['resid_plus_b'])
        r['removal_exact']=r['removal_pts']/100*r['ballots']; r['removal']=rhu(r['removal_exact'])
        r['from_offset']=0.0 if r['zeroed'] else b/100*r['ballots']; r['from_resid']=r['removal_exact']-r['from_offset']
        r['dem_off']=r['dem']-r['removal']; r['rep_off']=r['rep']+r['removal']
        r['dem_pct']=r['dem']/r['race_total']*100; r['rep_pct']=r['rep']/r['race_total']*100
        r['dem_pct_off']=r['dem_off']/r['race_total']*100; r['rep_pct_off']=r['rep_off']/r['race_total']*100
        r['winner']='D' if r['dem']>r['rep'] else 'R'; r['winner_off']='D' if r['dem_off']>r['rep_off'] else 'R'
        r['flips']=int(r['winner']!=r['winner_off'])
        r['dem_ro']=r['dem']-r['removal']; r['total_ro']=r['race_total']-r['removal']
    st=json.load(open(RAW+'2026_20261127/state.json'))
    so=[x for x in st['ballotItems'] if x['name'][0]['text']==ballot][0]['summaryResults']['ballotOptions']
    T=lambda k:sum(rows[c][k] for c in C)
    sw=dict(m=m,b=b,r2_reported=r2,fit_m=mf,fit_b=bf,dem=T('dem'),rep=T('rep'),race_total=T('race_total'),ballots=T('ballots'),
            removal=T('removal'),removal_exact=T('removal_exact'),from_offset=T('from_offset'),from_resid=T('from_resid'),
            zeroed=T('zeroed'),county_flips=T('flips'),counties_dem_before=sum(rows[c]['winner']=='D' for c in C),counties_dem_after=sum(rows[c]['winner_off']=='D' for c in C))
    assert sw['dem']==pick(so,dk) and sw['rep']==pick(so,rk)
    sw['margin']=sw['dem']-sw['rep']; sw['margin_off']=sw['margin']-2*sw['removal']; sw['margin_ro']=sw['margin']-sw['removal']
    sw['margin_pts']=sw['margin']/sw['race_total']*100; sw['margin_off_pts']=sw['margin_off']/sw['race_total']*100
    sw['margin_ro_pts']=sw['margin_ro']/(sw['race_total']-sw['removal'])*100
    sw['dem_pct']=sw['dem']/sw['race_total']*100; sw['rep_pct']=sw['rep']/sw['race_total']*100
    sw['dem_pct_off']=(sw['dem']-sw['removal'])/sw['race_total']*100; sw['rep_pct_off']=(sw['rep']+sw['removal'])/sw['race_total']*100
    sw['offset_share_pct']=sw['from_offset']/sw['removal_exact']*100
    sw['winner']='D' if sw['margin']>0 else 'R'; sw['winner_off']='D' if sw['margin_off']>0 else 'R'; sw['winner_ro']='D' if sw['margin_ro']>0 else 'R'
    out['races'][key]=dict(counties=rows,statewide=sw)
# corporation commission joint (vote for 2)
P,H=out['races']['corp_comm_pratte'],out['races']['corp_comm_hill']
st=json.load(open(RAW+'2026_20261127/state.json'))
cc={x['name'][0]['text']:x['voteCount'] for x in [b for b in st['ballotItems'] if b['name'][0]['text']=='Corporation Commissioner'][0]['summaryResults']['ballotOptions']}
before={'Pratte':P['statewide']['dem'],'Hill':H['statewide']['dem'],'Thompson':P['statewide']['rep'],'Heap':H['statewide']['rep'],'Cease':cc['Mike Cease']}
xp,xh=P['statewide']['removal'],H['statewide']['removal']
after=dict(before,Pratte=before['Pratte']-xp,Thompson=before['Thompson']+xp,Hill=before['Hill']-xh,Heap=before['Heap']+xh)
ro=dict(before,Pratte=before['Pratte']-xp,Hill=before['Hill']-xh)
top2=lambda d:'|'.join(sorted(sorted(d,key=lambda k:-d[k])[:2]))
out['corp_comm']=dict(before=before,after=after,removed_only=ro,seats_before=top2(before),seats_after=top2(after),seats_ro=top2(ro))
# seat-2 contest: second place vs third place
def s2(d):
    o=sorted(d,key=lambda k:-d[k]); return o[1],o[2],d[o[1]]-d[o[2]]
out['corp_comm']['seat2_before']=s2(before); out['corp_comm']['seat2_after']=s2(after); out['corp_comm']['seat2_ro']=s2(ro)
# ---------- historical, governor 2018 / 2022 / 2026
GOV={2018:dict(bal=B18,dem=D18,rep=R18),2022:dict(bal=B22,dem=G22['dem'],rep=G22['rep']),
     2026:dict(bal=BAL26,dem={c:out['races']['governor']['counties'][c]['dem'] for c in C},rep={c:out['races']['governor']['counties'][c]['rep'] for c in C})}
H_={}
m26,b26=LOCKED['governor']
for y,g in GOV.items():
    rec={}
    for c in C:
        Dy=REG[y][c]['Democratic']/REG[y][c]['Total']*100; S=g['dem'][c]/g['bal'][c]*100
        rec[c]=dict(ballots=g['bal'][c],dem=g['dem'][c],rep=g['rep'][c],regdem=REG[y][c]['Democratic'],regtot=REG[y][c]['Total'],D=Dy,S=S,G=S-Dy)
    mf,bf,r2=fit([rec[c]['D']/100 for c in C],[rec[c]['G'] for c in C])
    m,b=(m26,b26) if y==2026 else (round(mf,4),round(bf,4))
    for c in C:
        r=rec[c]; r['removal_own']=rhu(max(0.0,r['G']-m*r['D']/100)/100*r['ballots']); r['removal_2026line']=rhu(max(0.0,r['G']-m26*r['D']/100)/100*r['ballots'])
        r['zeroed_own']=int(r['G']-m*r['D']/100<0)
    T=lambda k:sum(rec[c][k] for c in C)
    s=dict(m=m,b=b,r2=r2,fit_m=mf,fit_b=bf,mean_G=float(np.mean([rec[c]['G'] for c in C])),pos_G=sum(rec[c]['G']>0 for c in C),
        pooled_G=T('dem')/T('ballots')*100-T('regdem')/T('regtot')*100,removal_own=T('removal_own'),removal_2026line=T('removal_2026line'),
        zeroed_own=T('zeroed_own'),dem=T('dem'),rep=T('rep'),ballots=T('ballots'),margin=T('dem')-T('rep'),
        margin_off=T('dem')-T('rep')-2*T('removal_own'),dem_gt_regdem=sum(rec[c]['dem']>rec[c]['regdem'] for c in C))
    H_[y]=dict(counties=rec,statewide=s)
out['historical']={str(k):v for k,v in H_.items()}
dG={}
for c in C:
    dG[c]=dict(dG_18_22=H_[2022]['counties'][c]['G']-H_[2018]['counties'][c]['G'],dG_22_26=H_[2026]['counties'][c]['G']-H_[2022]['counties'][c]['G'])
out['dG']=dG
out['dG_summary']={k:dict(mean=float(np.mean([dG[c][k] for c in C])),positive=sum(dG[c][k]>0 for c in C)) for k in ('dG_18_22','dG_22_26')}
# ---------- saturation groups (terciles by 2022 Dem registration share)
order=sorted(C,key=lambda c:-H_[2022]['counties'][c]['D'])
GR={'High Dem registration (baseline)':order[:5],'Middle':order[5:10],'Low Dem registration':order[10:]}
sat={}
tot_rem={y:H_[y]['statewide']['removal_own'] for y in (2022,2026)}; tot_bal=H_[2026]['statewide']['ballots']
for g,cs in GR.items():
    s=lambda y,k:sum(H_[y]['counties'][c][k] for c in cs)
    sat[g]=dict(counties='|'.join(cs),n=len(cs),D22_pooled=s(2022,'regdem')/s(2022,'regtot')*100,dem22=s(2022,'dem'),dem26=s(2026,'dem'),
        dem_chg_pct=(s(2026,'dem')/s(2022,'dem')-1)*100,regdem_chg_pct=(s(2026,'regdem')/s(2022,'regdem')-1)*100,
        votes_per_regdem22=s(2022,'dem')/s(2022,'regdem'),votes_per_regdem26=s(2026,'dem')/s(2026,'regdem'),
        mean_dG_18_22=float(np.mean([dG[c]['dG_18_22'] for c in cs])),mean_dG_22_26=float(np.mean([dG[c]['dG_22_26'] for c in cs])),
        removal_share22=s(2022,'removal_own')/tot_rem[2022]*100,removal_share26=s(2026,'removal_own')/tot_rem[2026]*100,
        ballots_share26=s(2026,'ballots')/tot_bal*100)
out['saturation']=sat
corr=np.corrcoef([H_[2022]['counties'][c]['D'] for c in C],[H_[2026]['counties'][c]['dem']/H_[2022]['counties'][c]['dem'] for c in C])[0,1]
out['saturation_corr_D22_demgrowth']=float(corr)
# ---------- change-form Surplus Equation sensitivity (governor): surplus = dS (= dG - |dR| for loss counties)
cf={}
for c in C:
    dS=H_[2026]['counties'][c]['S']-H_[2022]['counties'][c]['S']; Dn=H_[2026]['counties'][c]['D']
    cf[c]=dict(dS=dS,loss=int(REG[2026][c]['Democratic']<REG[2022][c]['Democratic']))
mf,bf,r2=fit([H_[2026]['counties'][c]['D']/100 for c in C],[cf[c]['dS'] for c in C])
for c in C:
    pts=max(0.0,cf[c]['dS']-(-1.3863)*H_[2026]['counties'][c]['D']/100); cf[c]['removal_pts']=pts; cf[c]['removal']=rhu(pts/100*BAL26[c])
rem=sum(cf[c]['removal'] for c in C); g=out['races']['governor']['statewide']
out['change_form']=dict(counties=cf,fit_m=mf,fit_b=bf,r2=r2,removal=rem,margin_off=g['margin']-2*rem,margin_ro=g['margin']-rem,
    margin_off_pts=(g['margin']-2*rem)/g['race_total']*100)
out['canvass_diffs']=[list(x) for x in CANVASS_DIFFS]; out['canvass_ballots_total']=BALC['TOTAL']
out['meta']=dict(asOf=json.load(open(RAW+'2026_20261127/state.json'))['election']['asOf'],isOfficial=True,ballots_total=sum(BAL26.values()),
    reg_total_2026=REG[2026]['TOTAL']['Total'],regdem_total_2026=REG[2026]['TOTAL']['Democratic'])
json.dump(out,open(ROOT+'verification/passA.json','w'),indent=1,default=lambda o:int(o) if isinstance(o,(np.integer,np.bool_)) else float(o))
for k,v in out['races'].items():
    s=v['statewide']; print(f"{k:20s} m={s['m']:.4f} b={s['b']:.4f} r2={s['r2_reported']:.4f} rem={s['removal']:,} margin {s['margin']:,} -> {s['margin_off']:,} ro {s['margin_ro']:,} zeroed {s['zeroed']} off% {s['offset_share_pct']:.1f}")
print(json.dumps(out['corp_comm'])); print({k:v['statewide'] for k,v in out['historical'].items()}); print(out['dG_summary']); print(json.dumps(out['saturation'],indent=0)); 
print({k:v for k,v in out['change_form'].items() if k!='counties'})
