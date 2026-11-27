"""PASS B: Python standard library only, exact Fractions. Shares no code with pass A.
Sources: 2026 statewide per-race breakdown endpoints (raw/2026_20261127/ballot_items/*.json, county rows under
ballotItemWithBreakdown.breakdownResults) + county ballots from statewide state.json localityElections; registration from the SOS
PDF reports via `pdftotext -layout` (never the CSVs); 2022 canvass via `pdftotext -layout` text lines; 2018 canvass via tesseract at
400 dpi --psm 4; census via csv module. OLS by closed form in exact rationals."""
import json, re, subprocess, os, tempfile, csv
from fractions import Fraction as F
ROOT='/workspace/az-reverse/'; RAW=ROOT+'raw/'
CO=['Apache','Cochise','Coconino','Gila','Graham','Greenlee','La Paz','Maricopa','Mohave','Navajo','Pima','Pinal','Santa Cruz','Yavapai','Yuma']
RC={'governor':('Governor_and_Lieutenant_Governor','Katie Hobbs','Andy Biggs'),'secretary_of_state':('Secretary_of_State','Adrian Fontes','Alexander Kolodin'),
 'attorney_general':('Attorney_General','Kris Mayes','Warren Petersen'),'treasurer':('State_Treasurer','Nick Mansour','Elijah Norton'),
 'superintendent':('Superintendent_of_Public_Instruction','Teresa Leyba Ruiz','Kimberly Yee'),'mine_inspector':('State_Mine_Inspector','Brian Matlock','Walter "Les" Presmyk'),
 'corp_comm_pratte':('Corporation_Commissioner','Clara Pratte','Kevin Thompson'),'corp_comm_hill':('Corporation_Commissioner','Jonathon Hill','Ralph Heap')}
def half_up(q):  # q Fraction >= 0
    n=q.numerator*2+q.denominator; return n//(2*q.denominator)
def intsin(s): return [int(x.replace(',','')) for x in re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})*(?![\d,])',s)]
def pdftext(p): return subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True,check=True).stdout.split('\n')
# ---- registration PDFs
def regpdf(fn,tag):
    L=pdftext(fn); res={}; cur=None
    hi=[i for i,l in enumerate(L) if l.strip().startswith('County') and 'Democratic' in l][0]
    heads=re.findall(r'Democratic|Green|Libertarian|No Labels|Republican|Other|Total',L[hi])
    for l in L[hi+1:]:
        s=l.strip()
        for c in CO+['Totals','Total']:
            if s.startswith(c+' ') or s.startswith(c+':'):
                if not (c=='Santa Cruz' and False): cur='TOTAL' if c.startswith('Total') else c
        if s.startswith('Santa') and not s.startswith('Santa Cruz'): cur='Santa Cruz'
        if (' '+tag+' ') in (' '+s+' ') and cur and cur not in res:
            v=intsin(s.split(tag,1)[1]); assert len(v)==len(heads),(fn,l,heads)
            res[cur]=dict(zip(heads,v))
            if cur=='TOTAL': break
    assert set(CO)<=set(res),(fn,sorted(res)); return res
REG={2018:regpdf(RAW+'registration/State_Voter_Registration_2018_General_2018-10-01.pdf','G.E. 2018'),
     2022:regpdf(RAW+'registration/State_Voter_Registration_2022_General.pdf','G.E. 2022'),
     2026:regpdf(RAW+'registration/State-Voter-Registration-November-2026.pdf','GE 2026')}
for y in REG:
    for c in CO: assert sum(v for k,v in REG[y][c].items() if k!='Total')==REG[y][c]['Total']
    assert sum(REG[y][c]['Total'] for c in CO)==REG[y]['TOTAL']['Total'], y
# ---- census
POP={}
for r in csv.DictReader(open(RAW+'census/co-est2025-alldata_arizona.csv',encoding='latin-1')):
    if r['COUNTY']!='000': POP[r['CTYNAME'][:-7]]=int(r['POPESTIMATE2025'])
# ---- scanned canvass reader: word boxes (tesseract --psm 11 tsv, 400 dpi gray) locate a row label; the row is re-rendered alone with a
# pdftoppm crop and read with --psm 7 (digits only). A row is accepted only if its 15 county cells sum to its printed TOTAL cell
# (and, where given, the TOTAL equals the expected statewide figure).
OCRLOG=[]
def reader(pdf,pages):
    td=tempfile.mkdtemp(); W=[]
    for pg in pages:
        subprocess.run(['pdftoppm','-r','400','-gray','-png','-f',str(pg),'-l',str(pg),pdf,td+f'/q{pg}'],check=True)
    for f in sorted(g for g in os.listdir(td) if g.startswith('q')):
        pg=int(re.match(r'q(\d+)-',f).group(1))
        for l in subprocess.run(['tesseract',td+'/'+f,'-','--psm','11','tsv'],capture_output=True,text=True).stdout.split('\n')[1:]:
            p_=l.split('\t')
            if len(p_)==12 and p_[11].strip(): W.append((pg,int(p_[6]),int(p_[7]),int(p_[8]),int(p_[9]),p_[11].strip().rstrip('*')))
    PAGE={}
    for f in sorted(g for g in os.listdir(td) if g.startswith('q')):
        PAGE[f]=subprocess.run(['tesseract',td+'/'+f,'-','--psm','6'],capture_output=True,text=True).stdout.split('\n')
    def orow(key,total=None):
        tried=[]
        for f,lines_ in PAGE.items():   # first: whole-page 400 dpi gray --psm 6 lines, tokens split on whitespace
            for line in lines_:
                toks=line.replace('*',' ').split()
                if key in toks:
                    v=[int(t.replace(',','')) for t in toks[toks.index(key)+1:] if re.fullmatch(r'\d{1,3}(,\d{3})*',t)][-16:]
                    if len(v)==16 and sum(v[:15])==v[15] and (total is None or v[15]==total):
                        OCRLOG.append((os.path.basename(pdf),key,'page-psm6',400)); return dict(zip(CO+['TOTAL'],v))
                    tried.append(('page',line))
        hits=[w for w in W if w[5]==key]; assert hits,key
        for hi,(page,x,y,wd,h,_) in enumerate(hits):
            band=[w for w in W if w[0]==page and w[1]>x and abs((w[2]+w[4]/2)-(y+h/2))<h and re.fullmatch(r'[\d,]+',w[5])]
            x=(min(w[1] for w in band)-25) if band else x+wd; wd=0
            for dpi,hm,psm in ((400,2.2,'7'),(500,2.2,'7'),(400,3.4,'6'),(500,3.4,'6'),(600,3.4,'6'),(350,2.2,'7'),(450,3.4,'6')):
                k=dpi/400; cf=td+f'/row_{key}_{hi}_{dpi}_{psm}'
                subprocess.run(['pdftoppm','-r',str(dpi),'-gray','-png','-f',str(page),'-l',str(page),'-x',str(int((x+wd)*k)),'-y',str(int((y+h/2-h*hm/2)*k)),'-W',str(int(6000*k)),'-H',str(int(h*hm*k)),pdf,cf],check=True)
                img=[g for g in os.listdir(td) if g.startswith(f'row_{key}_{hi}_{dpi}_{psm}')][0]
                out_=subprocess.run(['tesseract',td+'/'+img,'-','--psm',psm,'-c','tessedit_char_whitelist=0123456789, '],capture_output=True,text=True).stdout
                for line in out_.split('\n'):
                    v=[int(t.replace(',','')) for t in line.split() if t.replace(',','').isdigit()][-16:]
                    if len(v)==16 and sum(v[:15])==v[15] and (total is None or v[15]==total):
                        OCRLOG.append((os.path.basename(pdf),key,hi,dpi,psm,len(tried))); return dict(zip(CO+['TOTAL'],v))
                line=out_.replace('\n',' / ')
                tried.append((hi,dpi,line.strip()))
        # third: segment the row image into separate number cells by whitespace gaps, read each cell alone (psm 7, upscaled)
        from PIL import Image, ImageOps
        for hi,(page,x,y,wd,h,_) in enumerate(hits):
            band=[w for w in W if w[0]==page and w[1]>x and abs((w[2]+w[4]/2)-(y+h/2))<h and re.fullmatch(r'[\d,]+',w[5])]
            x0=(min(w[1] for w in band)-25) if band else x+wd
            src=[g for g in os.listdir(td) if g.startswith(f'q{page}-')][0]
            im=Image.open(td+'/'+src).convert('L')
            for hm in (1.6,2.0,1.3):
                row=im.crop((x0,int(y+h/2-h*hm/2),im.width,int(y+h/2+h*hm/2)))
                px=row.load(); Wd,Hd=row.size
                ink=[sum(1 for j in range(Hd) if px[i,j]<110) for i in range(Wd)]
                segs=[];start=None;gap=0
                for i,c in enumerate(ink):
                    if c>0:
                        if start is None: start=i
                        last=i;gap=0
                    elif start is not None:
                        gap+=1
                        if gap>40: segs.append((start,last)); start=None
                if start is not None: segs.append((start,last))
                vals=[]
                tall=im.crop((x0,int(y+h/2-h*1.5),im.width,int(y+h/2+h*1.5))); tp=tall.load(); TH=tall.size[1]; cy=TH//2
                for (a,b_) in segs:
                    # tight vertical bounds for this cell: ink-row run nearest the row centre
                    rr=[any(tp[i,j]<110 for i in range(a,b_+1,2)) for j in range(TH)]
                    j0=cy
                    if not rr[j0]:
                        near=[j for j in range(TH) if rr[j]]; j0=min(near,key=lambda j:abs(j-cy)) if near else cy
                    top=j0; bot=j0
                    while top>0 and rr[top-1]: top-=1
                    while bot<TH-1 and rr[bot+1]: bot+=1
                    reads=[]
                    for sc in (2,3,4):
                        cell=tall.crop((max(0,a-12),max(0,top-8),min(tall.size[0],b_+12),min(TH,bot+9)))
                        cell=ImageOps.expand(cell.resize((cell.width*sc,cell.height*sc)),border=40,fill=255)
                        cp=td+f'/cell_{key}.png'; cell.save(cp)
                        t=subprocess.run(['tesseract',cp,'-','--psm','7','-c','tessedit_char_whitelist=0123456789,'],capture_output=True,text=True).stdout.strip()
                        if re.fullmatch(r'\d{1,3}(,\d{3})*',t): reads.append(int(t.replace(',','')))
                    if reads: vals.append(max(set(reads),key=reads.count))
                v=vals[-16:]
                if len(v)==16 and sum(v[:15])==v[15] and (total is None or v[15]==total):
                    OCRLOG.append((os.path.basename(pdf),key,'cells',hi,hm)); return dict(zip(CO+['TOTAL'],v))
                tried.append(('cells',hi,hm,vals))
        raise AssertionError((key,tried))
    return orow
# ---- 2026: breakdown endpoints + localityElections
st=json.load(open(RAW+'2026_20261127/state.json'))
assert st['election']['isOfficialResults'] is True
BAL={}
loc_name={l['id'].lower():l['name'][0]['text'] for l in st['jurisdiction']['childLocalities']}
for le in st['localityElections']:
    nm=None
    for k,v in le.items():
        if isinstance(v,str) and v.lower() in loc_name: nm=loc_name[v.lower()]
    assert nm,le.keys(); BAL[nm.replace(' County','')]=int(le['ballotsCast'])
assert sorted(BAL)==sorted(CO)
BAL_API=dict(BAL)
r26=reader(RAW+'2026_canvass/2026-GE-Canvass-Signed.pdf',(1,3,4))
CB=r26('Cast'); BAL={c:CB[c] for c in CO}   # S uses the certified canvass ballots
DIFFS=[[c,'ballots_cast',BAL_API[c],CB[c]] for c in CO if BAL_API[c]!=CB[c]]
SURN={'Katie Hobbs':'Hobbs','Andy Biggs':'Biggs','Adrian Fontes':'Fontes','Alexander Kolodin':'Kolodin','Kris Mayes':'Mayes','Warren Petersen':'Petersen',
 'Nick Mansour':'Mansour','Elijah Norton':'Norton','Teresa Leyba Ruiz':'Ruiz','Kimberly Yee':'Yee','Brian Matlock':'Matlock','Walter "Les" Presmyk':'Presmyk',
 'Clara Pratte':'Pratte','Kevin Thompson':'Thompson','Jonathon Hill':'Hill','Ralph Heap':'Heap'}
def race26(fname,dn,rn):
    d=json.load(open(RAW+f'2026_20261127/ballot_items/{fname}.json'))['ballotItemWithBreakdown']; out={}
    for br in d['breakdownResults']:
        c=br['locality']['name'][0]['text'].replace(' County','')
        if c not in CO: continue
        o={x['name'][0]['text']:x['voteCount'] for x in br['ballotOptions']} if 'ballotOptions' in br else {x['name'][0]['text']:x['voteCount'] for x in br['summaryResults']['ballotOptions']}
        dd=[v for k,v in o.items() if k.startswith(dn)]; rr=[v for k,v in o.items() if k.startswith(rn)]; assert len(dd)==1 and len(rr)==1
        out[c]=(dd[0],rr[0],sum(o.values()),br['voteTotal'])
    assert sorted(out)==sorted(CO)
    sm={x['name'][0]['text']:x['voteCount'] for x in d['summaryResults']['ballotOptions']}
    assert sum(out[c][0] for c in CO)==[v for k,v in sm.items() if k.startswith(dn)][0]
    assert sum(out[c][1] for c in CO)==[v for k,v in sm.items() if k.startswith(rn)][0]
    for c in CO: assert out[c][2]==out[c][3]
    assert sum(out[c][2] for c in CO)==d['voteTotal']
    return out,sm
def ols(xs,ys):
    n=len(xs); mx=sum(xs)/n; my=sum(ys)/n
    sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys)); sxx=sum((x-mx)**2 for x in xs)
    m=sxy/sxx; b=my-m*mx; ssr=sum((y-(m*x+b))**2 for x,y in zip(xs,ys)); sst=sum((y-my)**2 for y in ys)
    return m,b,1-ssr/sst
def r4(q): # round Fraction to 4 decimals, half away from zero
    s=1 if q>=0 else -1; return s*F(half_up(abs(q)*10000),10000)
LOCK={'governor':(F('24.2672'),F('14.4575'))}
Dsh={y:{c:F(REG[y][c]['Democratic']*100,REG[y][c]['Total']) for c in CO} for y in REG}
R={}
for key,(fname,dn,rn) in RC.items():
    v,sm=race26(fname,dn,rn); rows={}
    cdn=r26(SURN[dn],[x for k_,x in sm.items() if k_.startswith(dn)][0]); crn=r26(SURN[rn],[x for k_,x in sm.items() if k_.startswith(rn)][0])
    for c in CO:
        dv,rv,tot,_=v[c]; S=F(dv*100,BAL[c])
        if cdn[c]!=dv: DIFFS.append([c,key+':dem',dv,cdn[c]])
        if crn[c]!=rv: DIFFS.append([c,key+':rep',rv,crn[c]])
        rows[c]=dict(pop=POP[c],ballots=BAL[c],ballots_api=BAL_API[c],canvass_dem=cdn[c],canvass_rep=crn[c],regdem=REG[2026][c]['Democratic'],regtot=REG[2026][c]['Total'],
            D=Dsh[2026][c],dem=dv,rep=rv,race_total=tot,S=S,G=S-Dsh[2026][c])
    fm,fb,r2=ols([rows[c]['D']/100 for c in CO],[rows[c]['G'] for c in CO])
    m,b=LOCK.get(key,(r4(fm),r4(fb)))
    for c in CO:
        r=rows[c]; r['line']=m*r['D']/100+b; r['resid']=r['G']-r['line']; r['b']=b; r['resid_plus_b']=r['G']-m*r['D']/100
        assert r['resid_plus_b']==r['resid']+b
        r['zeroed']=1 if r['resid_plus_b']<0 else 0; r['removal_pts']=r['resid_plus_b'] if r['resid_plus_b']>0 else F(0)
        r['removal_exact']=r['removal_pts']*r['ballots']/100; r['removal']=half_up(r['removal_exact'])
        r['from_offset']=F(0) if r['zeroed'] else b*r['ballots']/100; r['from_resid']=r['removal_exact']-r['from_offset']
        r['dem_off']=r['dem']-r['removal']; r['rep_off']=r['rep']+r['removal']
        for a,bb in (('dem_pct','dem'),('rep_pct','rep'),('dem_pct_off','dem_off'),('rep_pct_off','rep_off')): r[a]=F(r[bb]*100,r['race_total'])
        r['winner']='D' if r['dem']>r['rep'] else 'R'; r['winner_off']='D' if r['dem_off']>r['rep_off'] else 'R'
        r['flips']=1 if r['winner']!=r['winner_off'] else 0; r['dem_ro']=r['dem']-r['removal']; r['total_ro']=r['race_total']-r['removal']
    T=lambda k:sum(rows[c][k] for c in CO)
    s=dict(m=m,b=b,r2_reported=r2,fit_m=fm,fit_b=fb)
    for k in ('dem','rep','race_total','ballots','removal','removal_exact','from_offset','from_resid','zeroed'): s[k]=T(k)
    s['county_flips']=T('flips'); s['counties_dem_before']=sum(1 for c in CO if rows[c]['winner']=='D'); s['counties_dem_after']=sum(1 for c in CO if rows[c]['winner_off']=='D')
    s['margin']=s['dem']-s['rep']; s['margin_off']=s['dem']-s['removal']-(s['rep']+s['removal']); s['margin_ro']=s['dem']-s['removal']-s['rep']
    s['margin_pts']=F(s['margin']*100,s['race_total']); s['margin_off_pts']=F(s['margin_off']*100,s['race_total']); s['margin_ro_pts']=F(s['margin_ro']*100,s['race_total']-s['removal'])
    s['dem_pct']=F(s['dem']*100,s['race_total']); s['rep_pct']=F(s['rep']*100,s['race_total'])
    s['dem_pct_off']=F((s['dem']-s['removal'])*100,s['race_total']); s['rep_pct_off']=F((s['rep']+s['removal'])*100,s['race_total'])
    s['offset_share_pct']=s['from_offset']*100/s['removal_exact']
    for w,mk in (('winner','margin'),('winner_off','margin_off'),('winner_ro','margin_ro')): s[w]='D' if s[mk]>0 else 'R'
    R[key]=dict(counties=rows,statewide=s,summary_opts=sm)
# corp comm joint
sm=R['corp_comm_pratte']['summary_opts']
bef={'Pratte':sm['Clara Pratte'],'Hill':sm['Jonathon Hill'],'Thompson':sm['Kevin Thompson'],'Heap':sm['Ralph Heap'],'Cease':sm['Mike Cease']}
xp,xh=R['corp_comm_pratte']['statewide']['removal'],R['corp_comm_hill']['statewide']['removal']
aft=dict(bef); aft['Pratte']-=xp; aft['Thompson']+=xp; aft['Hill']-=xh; aft['Heap']+=xh
ro=dict(bef); ro['Pratte']-=xp; ro['Hill']-=xh
def rank(d): return sorted(d.items(),key=lambda kv:kv[1],reverse=True)
def seats(d): return '|'.join(sorted(k for k,_ in rank(d)[:2]))
def s2(d): r=rank(d); return [r[1][0],r[2][0],r[1][1]-r[2][1]]
CC=dict(before=bef,after=aft,removed_only=ro,seats_before=seats(bef),seats_after=seats(aft),seats_ro=seats(ro),seat2_before=s2(bef),seat2_after=s2(aft),seat2_ro=s2(ro))
# ---- 2022 canvass text
T22=pdftext(RAW+'2022/2022dec05_general_election_canvass_web.pdf')
def row16(l): v=intsin(l)[-16:]; assert len(v)==16 and sum(v[:15])==v[15],l; return dict(zip(CO+['TOTAL'],v))
B22=row16([l for l in T22 if l.strip().startswith('Total Ballots Cast')][0])
gi=[i for i,l in enumerate(T22) if l.strip()=='Governor'][0]
D22=row16([l for l in T22[gi:gi+30] if l.strip().startswith('(DEM) Katie Hobbs')][0]); R22=row16([l for l in T22[gi:gi+30] if l.strip().startswith('(REP) Kari Lake')][0])
r18=reader(RAW+'2018/2018_1203_signed_official_statewide_canvass.pdf',(1,2))
B18=r18('Cast'); D18=r18('Garcia'); R18=r18('Ducey')
# ---- historical
GV={2018:(B18,D18,R18),2022:(B22,D22,R22),2026:(BAL,{c:R['governor']['counties'][c]['dem'] for c in CO},{c:R['governor']['counties'][c]['rep'] for c in CO})}
m26,b26=LOCK['governor']; HI={}
for y,(bal,dm,rp) in GV.items():
    rec={c:dict(ballots=bal[c],dem=dm[c],rep=rp[c],regdem=REG[y][c]['Democratic'],regtot=REG[y][c]['Total'],D=Dsh[y][c],S=F(dm[c]*100,bal[c])) for c in CO}
    for c in CO: rec[c]['G']=rec[c]['S']-rec[c]['D']
    fm,fb,r2=ols([rec[c]['D']/100 for c in CO],[rec[c]['G'] for c in CO]); m,b=(m26,b26) if y==2026 else (r4(fm),r4(fb))
    for c in CO:
        q=rec[c]['G']-m*rec[c]['D']/100; q2=rec[c]['G']-m26*rec[c]['D']/100
        rec[c]['removal_own']=half_up(max(q,F(0))*rec[c]['ballots']/100); rec[c]['removal_2026line']=half_up(max(q2,F(0))*rec[c]['ballots']/100); rec[c]['zeroed_own']=1 if q<0 else 0
    S_=lambda k:sum(rec[c][k] for c in CO)
    HI[str(y)]=dict(counties=rec,statewide=dict(m=m,b=b,r2=r2,fit_m=fm,fit_b=fb,mean_G=sum(rec[c]['G'] for c in CO)/15,pos_G=sum(1 for c in CO if rec[c]['G']>0),
        pooled_G=F(S_('dem')*100,S_('ballots'))-F(S_('regdem')*100,S_('regtot')),removal_own=S_('removal_own'),removal_2026line=S_('removal_2026line'),zeroed_own=S_('zeroed_own'),
        dem=S_('dem'),rep=S_('rep'),ballots=S_('ballots'),margin=S_('dem')-S_('rep'),margin_off=S_('dem')-S_('rep')-2*S_('removal_own'),dem_gt_regdem=sum(1 for c in CO if rec[c]['dem']>rec[c]['regdem'])))
G=lambda y,c:HI[y]['counties'][c]['G']
DG={c:dict(dG_18_22=G('2022',c)-G('2018',c),dG_22_26=G('2026',c)-G('2022',c)) for c in CO}
DGS={k:dict(mean=sum(DG[c][k] for c in CO)/15,positive=sum(1 for c in CO if DG[c][k]>0)) for k in ('dG_18_22','dG_22_26')}
# saturation terciles by 2022 D
od=sorted(CO,key=lambda c:Dsh[2022][c],reverse=True)
GRP=[('High Dem registration (baseline)',od[:5]),('Middle',od[5:10]),('Low Dem registration',od[10:])]
SAT={}
for g,cs in GRP:
    h=lambda y,k:sum(HI[y]['counties'][c][k] for c in cs)
    SAT[g]=dict(counties='|'.join(cs),n=len(cs),D22_pooled=F(h('2022','regdem')*100,h('2022','regtot')),dem22=h('2022','dem'),dem26=h('2026','dem'),
        dem_chg_pct=F(h('2026','dem')*100,h('2022','dem'))-100,regdem_chg_pct=F(h('2026','regdem')*100,h('2022','regdem'))-100,
        votes_per_regdem22=F(h('2022','dem'),h('2022','regdem')),votes_per_regdem26=F(h('2026','dem'),h('2026','regdem')),
        mean_dG_18_22=sum(DG[c]['dG_18_22'] for c in cs)/len(cs),mean_dG_22_26=sum(DG[c]['dG_22_26'] for c in cs)/len(cs),
        removal_share22=F(h('2022','removal_own')*100,HI['2022']['statewide']['removal_own']),removal_share26=F(h('2026','removal_own')*100,HI['2026']['statewide']['removal_own']),
        ballots_share26=F(h('2026','ballots')*100,HI['2026']['statewide']['ballots']))
xs=[Dsh[2022][c] for c in CO]; ys=[F(HI['2026']['counties'][c]['dem'],HI['2022']['counties'][c]['dem']) for c in CO]
mx,my=sum(xs)/15,sum(ys)/15; cov=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
corr=float(cov)/((float(sum((x-mx)**2 for x in xs))*float(sum((y-my)**2 for y in ys)))**0.5)
# change-form sensitivity
CF={}
for c in CO:
    dS=HI['2026']['counties'][c]['S']-HI['2022']['counties'][c]['S']; pts=dS+F('1.3863')*Dsh[2026][c]/100
    pts=pts if pts>0 else F(0); CF[c]=dict(dS=dS,loss=1 if REG[2026][c]['Democratic']<REG[2022][c]['Democratic'] else 0,removal_pts=pts,removal=half_up(pts*BAL[c]/100))
fm,fb,r2=ols([Dsh[2026][c]/100 for c in CO],[CF[c]['dS'] for c in CO]); rem=sum(CF[c]['removal'] for c in CO); g=R['governor']['statewide']
CFO=dict(counties=CF,fit_m=fm,fit_b=fb,r2=r2,removal=rem,margin_off=g['margin']-2*rem,margin_ro=g['margin']-rem,margin_off_pts=F((g['margin']-2*rem)*100,g['race_total']))
for k in R: del R[k]['summary_opts']
out=dict(races=R,corp_comm=CC,historical=HI,dG=DG,dG_summary=DGS,saturation=SAT,saturation_corr_D22_demgrowth=corr,change_form=CFO,
    ocr_log_2018=OCRLOG,canvass_diffs=DIFFS,canvass_ballots_total=CB['TOTAL'],meta=dict(asOf=st['election']['asOf'],isOfficial=True,ballots_total=sum(BAL.values()),reg_total_2026=REG[2026]['TOTAL']['Total'],regdem_total_2026=REG[2026]['TOTAL']['Democratic']))
def enc(o):
    if isinstance(o,F): return float(o)
    raise TypeError(o)
json.dump(out,open(ROOT+'verification/passB.json','w'),indent=1,default=enc)
for k,v in R.items(): s=v['statewide']; print(k,float(s['m']),float(s['b']),s['removal'],s['margin'],s['margin_off'])
