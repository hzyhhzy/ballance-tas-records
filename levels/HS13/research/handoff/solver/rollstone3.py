"""Approach the stone pad at the bottom of the first long slope. Use the true inactive event as the objective."""
from wind3 import *
pad=(-716.0921,-216.66,-261.7695)
def run(seed,tag,st,eta,pr='-',gens=21,mode=0):
 st,eta,gens,mode=map(int,(st,eta,gens,mode))
 end=eta+55
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if r['lives']!=4:return
  tr=r['trace'];first=next((i for i,k,*_ in tr if k is None),None)
  ds,i,k=nearest(tr,pad)
  if not k:return
  a,b,c,u,v,w=k['position']+k['velocity']
  val=ds+.035*(i-eta)+.061*(w+13.6)+.005*abs(u)+.013*abs(a+716.3)
  if first:val=-14+.085*(first-eta)+.015*abs(a+716.1)+.014*abs(b+216.5)+.015*ds
  return val,bool(first),k['position']+k['velocity'],first,round(ds,4),r['energy']
 if not mode:
  ref=get('high26a')
  for off in range(-48,46,4):
   q=pool[0].copy();o=19094-eta+off
   q[st:end]=ref[st+o:end+o];pool.append(q)
  for i in range(max(st,eta-342),eta-75,11):
   for d in range(55,218,23):
    for k in (1,5,9):
     q=pool[0].copy();l=min(i+d,end);q[st:i]=[1]*(i-st);q[i:l]=[5]*(l-i);q[l:end]=[k]*(end-l);pool.append(q)
 pop=tune(p,pool,tag,end,score,n0=max(755,len(pool)+80),n=196,gens=gens,keep=64,trace=eta-105,stride=2 if mode==0 else 1,allowed=(1,1,1,1,1,5,5,5,5,9,9,9,4,8),nudge=41 if not mode else 26)
 if pop and pop[0][2]:
  cs=[dict(ranges=edits(get(tag+str(i)),st,end),limit=end,trace_from=eta-105,trace_stride=1)for i,r in enumerate(pop) if r[2]]
  first=min((t,i) for i,r in enumerate(p.ask(cs)) for t,k,*_ in r['trace'] if not k)
  m,j=first;y=get(tag+str(j))
  y[m:]=[0]*598+[1]*(len(y)-m-598)
  save(y,W/f'{tag}pad.tas')
  print('First inactive',m,'active',m+599,'parent',j,flush=True)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
