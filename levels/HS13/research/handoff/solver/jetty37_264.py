"""Joint optimization of the last turn and the end event with empirical crossing-time feedback."""
from fastcoil5 import *
def run(seed,tag,st,pr,lead=40,mode=0,gens=25,span=24,ref='record37Night'):
 st,lead,mode,gens,span=map(int,(st,lead,mode,gens,span))
 zeta=53252-lead;fin=53652-lead;goal=[-614.9,-610.02,-601.7,-597.8,-594.25,-588.15,-588.15,-588.15][mode]
 eta=zeta+[-3,61,151,227,290,399,399,399][mode];end=eta+[67,99,90,94,100,47,41,31][mode]
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if r['lives']!=6 or not r.get('ball') or r['energy']<5790:return
  tr=r['trace'];a,b,c,u,g,w=pose(r)
  if r['finish']:
   f=r['finish']
   return f-fin-1000,True,pose(r),f,r['sr_ms'],r['energy']
  def at(t):
   i,k=t[:2];x,y,z,v,h,t=k['position']+k['velocity']
   return abs(z-goal)+.74*max(0,-621.-y)+.071*max(0,5.-t)
  d,i,q=min((at(t),t[0],t[1])for t in tr if t[1])
  x,y,z,v,h,t=q['position']+q['velocity']
  tm=i+132*(goal-z)/max(6.,t)
  corner=abs(x-342.17)
  if mode==0:
   cost=.068*(tm-eta)+.67*d+.28*abs(x-343.965)+.61*abs(y+617.54)+.39*max(0,13.22-t)+.11*abs(v-.35)+.11*abs(h-2.1)
   cost+=.36*max(0,-616.63-b)+.32*max(0,10.2-w)-.088*(c+609.)+.082*max(0,abs(a-342.41)-1.57)
  elif mode in (1,2):
   X,Y,V,H,J=[(343.13,-616.43,-3.11,.64,10.23),(342.07,-619.91,.2,-6.2,12.72)][mode-1]
   cost=.079*(tm-eta)+.96*d+.24*abs(x-X)+.84*max(0,Y-y)+.094*abs(v-V)+.063*max(0,H-h)+.59*max(0,J-t)-.128*min(1.7,t-J)
   cost+=.32*max(0,abs(a-342.19)-1.81)+.48*max(0,-620.9-b)+.071*max(0,8.-w)-.069*(c-goal)
  elif mode<=4:
   cost=.078*(tm-eta)+.88*d+.19*corner+.37*max(0,corner-1.35)+.57*max(0,-619.9-y)+.09*abs(v)+.38*max(0,8.-t)-.137*(t-6.6)
   cost+=.83*max(0,abs(a-342.17)-1.93)+.78*max(0,-621.04-b)+.25*max(0,8.05-w)-.205*(c-goal)+.077*abs(u)
  else:
   near,j,k=nearest(tr,[342.17,-620.32,-587.90])
   cost=4.01*near+.072*(j-eta)+.31*corner+.17*max(0,7.-t)
  return cost,d<.7 and abs(a-342.17)<2.49 and b>-621.16,pose(r),round(tm,2),[round(m,3) for m in q['position']+q['velocity']],r['energy']
 if mode in(0,1,5):
  for ref0,n in [('refV12',0)]:
   z=get(ref0)
   for e in range(-27,27):
    shift=lead-n+e
    x=pool[0].copy();x[st:end]=z[st+shift:end+shift]
    pool.append(x)
  val=count=len(pool)
  for _ in range(329):
   x=pool[rng.randint(0,count-1)].copy()
   ta=sorted([zeta+round(v*1.1)+rng.randint(-9,9)for v in [-183,-122,-60,14,40,76,124,149]])
   for i,j,k in zip(ta,ta[1:]+[end],[9,5,6,rng.choice([2,6,10]),rng.choice([10,2,6]),6,rng.choice([6,2]),2]):
    lo=max(st,i);hi=min(end,j)
    if lo<hi:x[lo:hi]=[k]*(hi-lo)
   pool.append(x)
 print(tag,st,end,len(pool),flush=True)
 tune(p,pool,tag,end,score,n0=768,n=183,gens=gens,keep=67,goal=108,trace=max(st,eta-117),stride=5,nudge=span,allowed=(2,2,2,2,6,6,6,6,10,10,10,5,9,4,8,1,0)if mode<6 else(2,2,2,2,2,2,6,6,6,10,10,10,4,8,0),mutable=(st,end if mode!=5 else fin-108))
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
