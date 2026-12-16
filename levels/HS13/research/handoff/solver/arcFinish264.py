"""Try clean exit pulses on the best collisions. On the airborne part x and z
are independently controllable, so direct replay is enough to test a small grid."""
from side41 import *
def run(seed,tag,st,eta,focus,*prs):
 st,eta,focus=map(int,(st,eta,focus));Q=[B,A][focus];away=1+focus;toward=2-focus
 p=Probe(st,seed,nt);pc=p.seed;pars=[];seen=set()
 for name in prs:
  for i,q in enumerate(json.loads((W/(name+'.json')).read_bytes())):
   f=W/f'{name}{i}.tas'
   if not f.exists():continue
   x=load(f)
   if x[:st]!=pc[:st]:continue
   k=bytes(x[st:eta+15:2])
   if k in seen:continue
   seen.add(k);pars.append(x)
 end=eta+83
 def edits(a):
  return [[st+i,st+i+n,256+k]for i,k,n in runs(a)]
 def calc(cs,first,last,step):
  items=[dict(ranges=edits(o),limit=last,trace_from=first,trace_stride=step,pose=True)for o in cs]
  return many(p,items,115)
 roots=[bytes(q[st:end])for q in pars]
 valid=[]
 for j,r in enumerate(calc(roots,eta-55,end,2)):
  if not r.get('ball')or r['energy']<4100:continue
  tr=[(i,k)for i,k,*_ in r['trace']if k]
  i,k=max(tr,key=lambda q:q[1]['velocity'][1])
  x,y,z,u,g,w=k['position']+k['velocity'];d,t,a=nearest(r['trace'],Q)
  if g<3 or not a:continue
  dx=a['position'][0]-Q[0];dz=a['position'][2]-Q[2];h=a['position'][1]-Q[1]
  hstart=((i+2)//2)*2
  key=(round(x,4),round(y,4),round(z,4),round(g,4))
  valid.append((abs(h)+.07*abs(dx)+.017*abs(dz),j,hstart,key,dx,dz,d,t))
 valid.sort();cs=[];seen=set()
 for e,j,f,key,dx,dz,d,t in valid:
  if key in seen:continue
  seen.add(key)
  if len(seen)>39:break
  for lead in (-2,0,2):
   tt=f+lead;L=tt-st
   for k in [4+away,4+toward]:
    for n in (0,6,12,18,22,26,30,34,40,46,54):
     q=roots[j][:L]+bytes([k])*n+bytes([4])*(end-tt-n);cs.append(q)
    if dx>.08:
     for n in [8,18,30,38]:
      for m in [4,10,18]:
       q=roots[j][:L]+bytes([k&3])*m+bytes([k])*n+bytes([4])*max(0,end-tt-m-n);cs.append(q[:end-st])
  cs.append(roots[j])
 cs=list(dict.fromkeys(cs));print('options',len(pars),len(valid),len(cs),valid[:1],flush=True);table=[]
 for o,r in zip(cs,calc(cs,eta-14,end,2)):
  if not r.get('ball')or r['energy']<4100:continue
  d,t,a=nearest(r['trace'],Q)
  if not a:continue
  x,y,z,u,g,w=pose(r)
  good=r['energy']>=4220 and touched(r,Q)
  err=-31-.16*(x+503)-.067*u+.018*abs(w)+.029*abs(z-Q[2])+.46*max(0,-291.5-y) if good else d-3.
  table.append([err,list(o[::2]),good,pose(r),t,d,a['position']+a['velocity'],r['energy'],o])
 table.sort(key=lambda x:x[0]);events=[];seen.clear()
 for row in table:
  key=tuple(round(k,4)for k in row[3])
  if key in seen:continue
  seen.add(key);v=pc.copy();v[st:end]=row[-1]
  save(v,W/(tag+str(len(events))+'.tas'));events.append(row[:-1])
  if len(events)==56:break
 (W/(tag+'.json')).write_text(json.dumps(events))
 print('result',tag,sum(o[2]for o in events),events[0][2:]if events else 'empty',flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
