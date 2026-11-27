"""Plain-language graphics (sister-repo style): one per race, statewide totals one bar per race, Governor top-ten counties."""
import json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT='/workspace/az-reverse/'; G=ROOT+'repo/graphics/'; os.makedirs(G,exist_ok=True)
assert json.load(open(ROOT+'verification/compare.json'))['mismatches']==0
A=json.load(open(ROOT+'verification/passA.json')); res=A['races']
BG,FG,SUB,BLUE,RED,GREY,FOOT='#0b0b0d','white','#b5b5b5','#2f7bff','#ff3333','#55575c','#1c1c20'
TITLE='when you remove the injection equation / share injection, this is what happens'
SRC='Source: Arizona Secretary of State · 2026 official results (state canvass certified Nov 23, 2026)'
REG='Measured against Arizona Democratic active registration (SOS, Nov 2026 report, G.E. row) · A hypothesis to examine'
INFO=[('governor','GOVERNOR','Katie Hobbs / John Giles','Andy Biggs / Sine Kerr','Hobbs','Biggs'),
 ('secretary_of_state','SECRETARY OF STATE','Adrian Fontes','Alexander Kolodin','Fontes','Kolodin'),
 ('attorney_general','ATTORNEY GENERAL','Kris Mayes','Warren Petersen','Mayes','Petersen'),
 ('treasurer','STATE TREASURER','Nick Mansour','Elijah Norton','Mansour','Norton'),
 ('superintendent','SUPERINTENDENT OF PUBLIC INSTRUCTION','Teresa Leyba Ruiz','Kimberly Yee','Leyba Ruiz','Yee'),
 ('mine_inspector','STATE MINE INSPECTOR','Brian Matlock','Walter "Les" Presmyk','Matlock','Presmyk')]
def canvas():
    f=plt.figure(figsize=(10.24,10.24),dpi=200); f.patch.set_facecolor(BG)
    ax=f.add_axes([0,0,1,1]); ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off')
    ax.add_patch(Rectangle((0,0),1,0.05,color=FOOT)); ax.text(0.5,0.025,SRC,color=SUB,ha='center',va='center',fontsize=10.5)
    return f,ax
def bar(ax,y,d,r,dn,rn):
    x0,w,h=0.06,0.88,0.09; other=max(0.0,100-d-r)
    ax.add_patch(Rectangle((x0,y),w*d/100,h,color=BLUE)); ax.add_patch(Rectangle((x0+w*d/100,y),w*other/100,h,color=GREY))
    ax.add_patch(Rectangle((x0+w*(d+other)/100,y),w*r/100,h,color=RED)); ax.plot([0.5,0.5],[y-0.01,y+h+0.01],color='white',ls='--',lw=1.5)
    ax.text(x0+0.012,y+h/2,f'{dn} {d:.2f}%',color='white',fontsize=19,weight='bold',va='center')
    ax.text(x0+w-0.012,y+h/2,f'{rn} {r:.2f}%',color='white',fontsize=19,weight='bold',va='center',ha='right')
    m=d-r; wn,col=(dn,BLUE) if m>0 else (rn,RED)
    ax.text(0.5,y-0.035,f'{wn} wins by {abs(m):.2f} pts',color=col,fontsize=21,weight='bold',ha='center',va='center')
for i,(k,T,D,R,dn,rn) in enumerate(INFO,1):
    s=res[k]['statewide']; f,ax=canvas()
    ax.text(0.5,0.955,TITLE,color=FG,fontsize=14.5,weight='bold',ha='center',va='center')
    ax.text(0.5,0.905,f'ARIZONA {T}',color=FG,fontsize=30 if len(T)<20 else 22,weight='bold',ha='center',va='center')
    ax.text(0.5,0.862,f'{D} (D)  vs  {R} (R)  ·  2026 official',color=SUB,fontsize=13.5,weight='bold',ha='center',va='center')
    ax.text(0.06,0.805,'ACTUALLY WAS (CERTIFIED)',color=FG,fontsize=20,weight='bold',va='center'); bar(ax,0.68,s['dem_pct'],s['rep_pct'],dn,rn)
    ax.text(0.06,0.585,'WITH THE INJECTION REMOVED',color=FG,fontsize=20,weight='bold',va='center'); bar(ax,0.46,s['dem_pct_off'],s['rep_pct_off'],dn,rn)
    ax.text(0.5,0.315,f"{s['removal']:,}",color=FG,fontsize=74,weight='bold',ha='center',va='center')
    ax.text(0.5,0.225,'votes removed by the injection equation',color=FG,fontsize=25,weight='bold',ha='center',va='center')
    ax.text(0.5,0.165,'Removed from the Democrat and moved to the Republican, county by county.\nThis is a hypothesis to examine, not proof.',color=FG,fontsize=14,ha='center',va='center',linespacing=1.5)
    lab='Locked Arizona line' if k=='governor' else 'Arizona line for this race'
    ax.text(0.5,0.095,f"{lab}: gap = {s['m']:.4f}(D/100) + {s['b']:.4f}  ·  all 15 counties\n{REG.split(' · ')[0]}",color=SUB,fontsize=10.5,ha='center',va='center',linespacing=1.5)
    f.savefig(G+f'{i}_AZ_{k}_injection_removed.png',facecolor=BG); plt.close(f)
# 7: Corporation Commission (vote for 2)
cc=A['corp_comm']; f,ax=canvas()
ax.text(0.5,0.955,TITLE,color=FG,fontsize=14.5,weight='bold',ha='center',va='center')
ax.text(0.5,0.905,'ARIZONA CORPORATION COMMISSION',color=FG,fontsize=26,weight='bold',ha='center',va='center')
ax.text(0.5,0.862,'Vote for 2 · top two win · 2026 official',color=SUB,fontsize=13.5,weight='bold',ha='center',va='center')
P=[('Pratte','Clara Pratte (D)',BLUE),('Hill','Jonathon Hill (D)',BLUE),('Thompson','Kevin Thompson (R)',RED),('Heap','Ralph Heap (R)',RED)]
mx=max(max(cc['before'].values()),max(cc['after'].values()))
for title,dd,y0,seats in (('ACTUALLY WAS (CERTIFIED)',cc['before'],0.80,cc['seats_before']),('WITH THE INJECTION REMOVED',cc['after'],0.52,cc['seats_after'])):
    ax.text(0.06,y0,title,color=FG,fontsize=19,weight='bold',va='center')
    for j,(kk,nm,col) in enumerate(P):
        y=y0-0.05-j*0.052; w=0.44*dd[kk]/mx
        ax.add_patch(Rectangle((0.33,y-0.019),w,0.038,color=col)); ax.text(0.31,y,nm,color='white',fontsize=14,weight='bold',ha='right',va='center')
        ax.text(0.33+w+0.01,y,f"{dd[kk]:,}"+('  ✔ seat' if kk in seats.split('|') else ''),color='white',fontsize=13.5,weight='bold',va='center')
xp,xh=res['corp_comm_pratte']['statewide']['removal'],res['corp_comm_hill']['statewide']['removal']
ax.text(0.5,0.215,f'{xp:,}  and  {xh:,}',color=FG,fontsize=40,weight='bold',ha='center',va='center')
ax.text(0.5,0.16,'votes removed by the injection equation (Pratte and Hill, measured separately)',color=FG,fontsize=15,weight='bold',ha='center',va='center')
ax.text(0.5,0.11,'Pratte\'s removal moved to Thompson, Hill\'s to Heap, county by county. A hypothesis to examine, not proof.',color=FG,fontsize=12,ha='center',va='center')
ax.text(0.5,0.075,f"Arizona lines: Pratte gap = {res['corp_comm_pratte']['statewide']['m']:.4f}(D/100) + {res['corp_comm_pratte']['statewide']['b']:.4f} · Hill gap = {res['corp_comm_hill']['statewide']['m']:.4f}(D/100) + {res['corp_comm_hill']['statewide']['b']:.4f}",color=SUB,fontsize=10,ha='center',va='center')
f.savefig(G+'7_AZ_corporation_commission_injection_removed.png',facecolor=BG); plt.close(f)
# 8: statewide totals, one bar per race
f,ax=canvas()
ax.text(0.5,0.95,'ARIZONA 2026:',color=FG,fontsize=32,weight='bold',ha='center',va='center')
ax.text(0.5,0.905,'VOTES REMOVED BY THE INJECTION EQUATION',color=FG,fontsize=23,weight='bold',ha='center',va='center')
ax.text(0.5,0.865,'One bar per race · 2026 official (certified Nov 23, 2026)',color=SUB,fontsize=14,weight='bold',ha='center',va='center')
BARS=[('governor','Governor'),('secretary_of_state','Secretary of State'),('attorney_general','Attorney General'),('treasurer','State Treasurer'),
 ('superintendent','Superintendent of Public Instruction'),('mine_inspector','State Mine Inspector'),('corp_comm_pratte','Corporation Commission: Pratte (D)'),('corp_comm_hill','Corporation Commission: Hill (D)')]
mx=max(res[k]['statewide']['removal'] for k,_ in BARS); y=0.79
for k,nm in BARS:
    v=res[k]['statewide']['removal']; w=0.62*v/mx
    ax.add_patch(Rectangle((0.06,y-0.024),w,0.048,color=RED)); ax.text(0.06,y+0.04,nm,color='white',fontsize=13.5,weight='bold',va='center')
    ax.text(0.06+w+0.015,y,f'{v:,}',color='white',fontsize=19,weight='bold',va='center'); y-=0.083
ax.text(0.5,0.11,'Each race measured separately. Same voters, so races are not added together.',color=FG,fontsize=13.5,ha='center',va='center')
ax.text(0.5,0.078,REG,color=SUB,fontsize=9.5,ha='center',va='center')
f.savefig(G+'8_AZ_total_votes_removed_by_race.png',facecolor=BG); plt.close(f)
# 9: Governor top ten counties
g=res['governor']['counties']; top=sorted(g,key=lambda c:-g[c]['removal'])[:10]; f,ax=canvas()
ax.text(0.5,0.95,'ARIZONA GOVERNOR 2026: TOP TEN COUNTIES',color=FG,fontsize=24,weight='bold',ha='center',va='center')
ax.text(0.5,0.905,'Votes removed by the injection equation, by county',color=FG,fontsize=18,weight='bold',ha='center',va='center')
ax.text(0.5,0.865,'Locked Arizona line: gap = 24.2672(D/100) + 14.4575 · 2026 official',color=SUB,fontsize=13,ha='center',va='center')
mx=g[top[0]]['removal']; y=0.8
for i,c in enumerate(top,1):
    v=g[c]['removal']; w=0.42*v/mx
    ax.add_patch(Rectangle((0.27,y-0.026),w,0.052,color=RED)); ax.text(0.25,y,f'{i}. {c}',color='white',fontsize=17,weight='bold',va='center',ha='right')
    ax.text(0.27+w+0.012,y,f"{v:,}  ({g[c]['removal_pts']:.2f} pts)",color='white',fontsize=16,weight='bold',va='center'); y-=0.064
tot=sum(g[c]['removal'] for c in top); S=res['governor']['statewide']['removal']
ax.text(0.5,0.125,f'Top ten together: {tot:,} of {S:,} votes removed statewide ({100*tot/S:.1f}%)',color=FG,fontsize=14,ha='center',va='center')
ax.text(0.5,0.085,REG,color=SUB,fontsize=9.5,ha='center',va='center')
f.savefig(G+'9_AZ_governor_top10_counties.png',facecolor=BG); plt.close(f)
print(sorted(os.listdir(G)))
