"""Follow a fast second-sector exit well past the last hoop. Score the gate at its real crossing."""
from launch21 import *
def run(seed,tag,st,goal,pr,m=0,g=24,profile=0,until=0):
 st,goal,m,g,profile,until=map(int,(st,goal,m,g,profile,until));end=goal+[-294,-205,-132,-76,42,22][m]
 cp_mode=m>=4
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 if cp_mode:
  normal=p.ask
  def gate(batch):
   for trial in batch:trial.update(stop_at_checkpoint=True)
   return normal(batch)
  p.ask=gate
 def score(r):
  if r['lives']!=4 or not r.get('ball') or r['energy']<2525:return
  a,y,z,u,v,w=pose(r);x=a+724.065;cp=r.get('checkpoint')
  if cp_mode:
   if not cp:return 88+abs(x)+abs(z-536)+abs(y+154),False,pose(r),None
   # Extrapolate the rollout briefly to distinguish sub-frame ties.
   time=cp-goal
   ext=(z-538.27)*9.76+3.38*(w+13.29)
   if m==4:err=time+.48*ext+.27*abs(x)+.086*abs(u)+.07*abs(y+154.61)
   else:err=time+.157*ext+.19*abs(x)+.05*abs(u)+.021*abs(v)
   return err,time<1 and w<-12.16,pose(r),cp,round(ext,3),r['energy']
  target_z=538.25+.102*(goal-end)
  c=z-target_z+.234*(w+13.55)
  c+=.029*abs(x)+.039*abs(u)+.35*max(0,abs(x+.15*u)-2.27)+.18*max(0,abs(x)-2.81)+1.1*max(0,-154.83-y)
  c+=.024*abs(y+154.29)+.011*abs(v)
  if profile==1:c+=.112*abs(abs(x)-1.91)-.086*min(1.6,v)+.067*(w+13.3)
  elif profile==2:c+=.081*abs(x)-.019*min(2.9,v)+.15*(w+13.3)
  if m==3:c+=.14*abs(x)+.061*abs(u)
  return c,abs(x)<3.25 and y>-155.35 and w<-12.74,pose(r),r['energy']
 L=min(14,len(pool))
 for _ in range(170):
  x=rng.choice(pool[:L]).copy();t=rng.randint(st,end-22);b=min(end,t+rng.randint(2,112))
  if rng.random()<.42:
   k=rng.choice([9,10]);n=max(1,rng.randint(1,(b-t)//2));x[t:t+n]=[k]*n;x[b-n:b]=[19-k]*n
  else:x[t:b]=[rng.choice((8,8,8,8,9,10))]*(b-t)
  pool.append(x)
 tune(p,pool,tag,end,score,n0=672,n=257,gens=g,keep=79,goal=999,trace=end+1,allowed=(8,8,8,8,8,8,8,8,9,9,9,10,10,10,2,1),nudge=27,mutable=(st,min(until or end,end)))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
