"""Adapt the reference accelerating chord to a changed spiral phase."""
from fastcoil5 import *
def run(seed,tag,st,pr,j,lead,mode=0,gens=22,width=17,href=0):
 st,j,lead,mode,gens,width,href=map(int,(st,j,lead,mode,gens,width,href))
 ref=get('refV12');target=points[j];eta=[50692,52292][j]-lead;end=eta+([174,254,345,480,539][mode])
 if href:end=href
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 # Allow ±24 frames at the cut in the helix. Phase offsets advance the turns independently.
 if mode<=1:
  m=pool[0]
  for delta in range(-30,31):
   y=m.copy();const=lead+delta
   y[st:end]=ref[st+const:end+const]
   pool.append(y)
  for times in range(420):
   x=m.copy();t1=eta-99+rng.randint(-15,11);t2=t1+rng.randint(154,183)
   t0=t1-61+rng.randint(-13,14)
   off=lead+rng.randint(-12,13)
   x[st:max(t0,st)]=ref[st+off:max(t0,st)+off]
   a=t2+rng.randint(46,72);b=a+rng.randint(47,75);c=b+rng.randint(52,73)
   for l,h,k in zip((t0,t1,t2,a,b,c),(t1,t2,a,b,c,end),(6,9,5,6,10,9)):
    h=min(end,h);l=max(l,st)
    if h>l:x[l:h]=[k]*(h-l)
   pool.append(x)
 def score(r):
  if not r.get('ball')or r['lives']!=6:return
  tr=r['trace'];d,i,k=nearest(tr,target)
  if not k or d>4.21:return
  got=touched(r,target);q=pose(r)
  a,h,t,u,b=phase(q)
  ai,hi,ti,ui,bi=phase(k['position']+k['velocity'])
  y=q[1];g=q[4];dy=y-h
  safe=(3.45 if mode==0 else 3.53)<b<4.57 and abs(dy)<(.89 if mode<3 else .45) and t>9.27 and g>-1.71 and abs(u)<3.84
  phasecost=.036*abs(math.remainder(ai-[1.58,1.73][j],math.tau))+.0018*abs(i-eta)
  if mode<2:
   err=-.81*h-.19*y-.137*min(13.78,t)+.043*abs(u)+.075*abs(b-3.86)+.038*abs(dy)+.139*max(0,-1.-g)+.046*max(0,g-3.8)
   err+=.031*abs(ti-9.77)+phasecost+.056*max(0,11.62-t)
  else:
   err=-.86*h-.14*y-.117*min(13.56,t)+.041*abs(u)+.113*abs(b-4.08)+.11*abs(dy)+.14*max(0,.72-g)+.045*max(0,g-3.31)+.23*max(0,11.92-t)**2+.10*phasecost
  if not got:err+=25.+4.2*max(0,d-2.99)
  if not safe:err+=3.87+.27*abs(dy)+.148*abs(u)+.39*max(0,-g-1.)+.16*abs(4.08-b)
  return err,got and safe,q,i,*[round(x,4) for x in(d,h,t,u,b,ai,ti)],r['energy']
 keys=(10,10,10,9,9,9,9,9,5,5,5,6,6,6,2,1,4,8,0)
 print('inputs',len(pool),st,end,flush=True)
 tune(p,pool,tag,end,score,n0=681 if mode<=1 else 529,n=170,gens=gens,keep=63,goal=93,nudge=width,trace=max(st,eta-136),stride=4,allowed=keys)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
