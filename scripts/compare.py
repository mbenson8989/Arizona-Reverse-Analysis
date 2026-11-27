"""Compare pass A and pass B leaf by leaf. Every key present in either pass must be present in both (except pass-specific logs).
Integers and strings must be identical; real numbers must agree to 1e-9 relative. Writes verification/compare.json."""
import json, sys
V='/workspace/az-reverse/verification/'
A=json.load(open(V+'passA.json')); B=json.load(open(V+'passB.json'))
SKIP={'ocr_log_2018'}
cnt={'total':0,'mismatches':0}; by={}; bad=[]
def bucket(path):
    if path[0]=='races': return f"race:{path[1]}:{'county' if path[2]=='counties' else 'statewide'}"
    return path[0]
def walk(a,b,path):
    if isinstance(a,dict) or isinstance(b,dict):
        if not (isinstance(a,dict) and isinstance(b,dict)): rec(path,a,b,False); return
        ka=set(a)-SKIP; kb=set(b)-SKIP
        for k in ka|kb:
            if k not in a or k not in b: rec(path+[k],a.get(k,'<missing>'),b.get(k,'<missing>'),False)
            else: walk(a[k],b[k],path+[k])
        return
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,path+[str(i)])
        return
    if isinstance(a,bool) or isinstance(b,bool): ok=a==b
    elif isinstance(a,int) and isinstance(b,int): ok=a==b
    elif isinstance(a,(int,float)) and isinstance(b,(int,float)): ok=abs(a-b)<=1e-9*max(1.0,abs(a),abs(b))
    else: ok=a==b
    rec(path,a,b,ok)
def rec(path,a,b,ok):
    k=bucket(path); by.setdefault(k,[0,0]); by[k][0]+=1; cnt['total']+=1
    if not ok: by[k][1]+=1; cnt['mismatches']+=1; bad.append(('/'.join(path),a,b))
walk(A,B,[])
res=dict(total_checks=cnt['total'],mismatches=cnt['mismatches'],by_group={k:dict(checks=v[0],mismatches=v[1]) for k,v in sorted(by.items())},examples=bad[:30])
json.dump(res,open(V+'compare.json','w'),indent=1)
print(json.dumps(res,indent=1)[:4000])
sys.exit(1 if cnt['mismatches'] else 0)
