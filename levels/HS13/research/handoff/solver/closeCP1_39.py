"""Require CP1 below the dish, all follower rewards and the same state after an even pause."""
from firsthop import *
def paused(x,t,n):
 assert n>=4 and not n%2 and not x[t]&128
 key=(x[t]&15)
 return x[:t]+[key|128]+[key]*(n-1)+[key|128]+x[t+1:]
def solve(seed,tag,st,end,target=0,pr='-',maxpause=552,cut=0,hold=0,depth=3):
 st,end,target,maxpause,cut,hold,depth=map(int,(st,end,target,maxpause,cut,hold,depth))
 p=Probe(st,seed,nt)
 pool=parents(seed,pr,st)[:depth]
 for q in pool:
  if cut:q[cut:]=[hold]*(len(q)-cut)
  for i in range(st,end):q[i]&=15
 def command(x,n=0):
  return dict(ranges=edits(x,st,end+n),limit=end+n,pose=True,stop_at_checkpoint=True)
 base=p.ask([command(q) for q in pool]);best=[];rows=[];seen=set()
 for j,u in enumerate(base):
  print('no pause',j,u.get('checkpoint'),u['energy'],u['lives'],u['sr_ms'],[round(q,3)for q in pose(u)],flush=True)
 def rank(a):
  f,n,t,j,e,eq,err,de,cp,sr,k=a
  x,y,z,u,g,w=k
  penalty=5*max(0,w+13.1)+6*(z-848.23)+4*abs(u-5.3)+5*max(0,y+55.54)
  return -e,not eq,f+penalty,n,err,-t
 def evaluate(cases):
  todo=[];cs=[]
  for j,t,n in cases:
   if (j,t,n)in seen:continue
   b=base[j].get('checkpoint')
   if not b or n<4 or n%2 or n>maxpause or t<st or t>b-12:continue
   seen.add((j,t,n));todo.append((j,t,n));cs.append(command(paused(pool[j],t,n),n))
  for (j,t,n),r in zip(todo,many(p,cs)):
   cp=r.get('checkpoint');original=base[j]
   if not cp or not r.get('ball')or original['lives']!=r['lives']:continue
   e=r['energy'];delay=cp-n-original['checkpoint']
   exact=r['ball']==original['ball'] and not delay
   diff=math.dist(pose(r),pose(original))
   row=(cp-n,n,t,j,e,exact,diff,delay,cp,r['sr_ms'],[round(q,4) for q in pose(r)])
   rows.append(row)
   if e>=target and exact and row[-1][1]<-52.0:best.append(row)
  best.sort(key=rank)
 for j,r in enumerate(base):
  if r.get('checkpoint') and r['energy']>=target and pose(r)[1]<-52.:
   a=r['checkpoint'];best.append((a,0,a,j,r['energy'],True,0.,0,a,r['sr_ms'],pose(r)))
 fast=[j for j,r in enumerate(base) if r.get('checkpoint')]
 evaluate((j,t,d)for j in fast for t in range(base[j]['checkpoint']-13,st-1,-3) for d in (maxpause,128,174))
 if not best:
  print('No valid pause. Top samples',sorted(rows,key=lambda q:-q[4])[:2]);p.close();return
 print('even coarse',best[0],flush=True)
 # Cover the gap between a pair of successful start phases. For each launch phase binary search the shortest even pause.
 a,_,__,___,e,*_=best[0];est={}
 for b in best:
  if b[4]==e and b[0]==a and b[1]:
   k=b[3],b[2];est[k]=min(b[1],est.get(k,99999))
 op=sorted(est,key=est.get)[:8]
 test=set((j,t+d)for j,t in op for d in (-7,0,7))
 if best[0][1] and test:
  lower={k:2 for k in test};upper={k:maxpause+2 for k in test}
  for _ in range(9):
   for y in rows:
    _,n,t,j,qe,exact,_,_,cp,*_=y
    k=(j,t)
    if k not in test:continue
    if qe>=e:upper[k]=min(upper[k],n)
    elif n<upper[k]:lower[k]=max(lower[k],n)
   evaluate((j,t,((lower[j,t]+upper[j,t])//4)*2) for j,t in test if upper[j,t]-lower[j,t]>=4)
  a,d,t,j,*_=best[0]
  evaluate((j,t+b,d+n)for b in range(-17,18) for n in range(-8,4,2))
 a,d,t,j,e,exact,*_=best[0]
 if d:evaluate((j,t,n)for n in range(4,min(d+62,maxpause)+1,2))
 got=best[0];a,d,t,j,e,exact,*_=got
 print('result',got,'samples',len(rows),flush=True)
 x=paused(pool[j],t,d) if d else pool[j]
 q=[i for i,k in enumerate(x[:a+d+1])if k&128];assert len(q)%2==0 and all((b-i)%2==0 for i,b in zip(q[::2],q[1::2]))
 save(x,W/(tag+'.tas'))
 (W/(tag+'.json')).write_text(json.dumps(best[:60]))
 report={'winner':best[0],'pauses':q,'energy':e,'no_pause':[{k:r.get(k) for k in ('checkpoint','energy','lives','sr_ms','ball')} for r in base],'duration_trials':sorted([r for r in rows if r[2:4]==(t,j)],key=lambda w:w[1])}
 (W/(tag+'-test.json')).write_text(json.dumps(report,indent=1))
 p.close()
if __name__=='__main__':solve(*sys.argv[1:])
