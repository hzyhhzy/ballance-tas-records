"""Keep the ball on the high rail while passing through the two hoops. Avoid a long skid in the center trough."""
from launch21 import *
def run(seed,tag,st,end,pr='-',mode=0,gens=26,eta=10788,side=-1):
 st,end,mode,gens,eta,side=map(int,(st,end,mode,gens,eta,side))
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 print('pool',len(pool),flush=True)
 def score(r):
  if r['lives']!=4 or r['energy']<2510 or not r.get('ball'):return
  x,y,z,v,g,w=pose(r);off=(x+723.985)*side
  def level(c):return -152.63+.08745*(c-623.35)
  def near(k):
   a,b,c,u,s,h=k['position']+k['velocity'];d=(a+723.985)*side
   return .69*abs(c-624.5)+.88*abs(d-.68)+1.15*max(0,-151.27-b)+.78*max(0,b+150.55)+.088*abs(u*side-1.5)+.09*abs(s+1.24)+.18*max(0,h+13.6)
  def land(k):
   a,b,c,u,s,h=k['position']+k['velocity'];d=(a+723.985)*side
   return .58*abs(c-619.48)+.56*abs(d-1.08)+1.38*max(0,-151.55-b)+.068*abs(u*side-1.16)+.067*abs(s+.85)+.14*max(0,h+13.6)
  def upper(k):
   a,b,c,u,s,h=k['position']+k['velocity'];d=(a+723.985)*side
   return .52*abs(c-612.3)+.44*abs(d-1.55)+1.12*max(0,-151.82-b)+.05*abs(u)+.04*abs(s+1.16)+.16*max(0,h+13.62)
  def pick(metric):return min((metric(k)+.011*(i-eta),i,k)for i,k,*_ in r['trace']if k)
  a,t,k=pick(near);b,h,q=pick(land);c,j,m=pick(upper)
  tail=.164*(z-619.5)+.064*abs(off-1.14)+.136*(w+14.5)+1.27*max(0,level(z)+1.29-y)+.036*abs(v)
  if mode==0:e=a+.246*b+.16*tail
  elif mode==1:e=b+.03*a+.59*tail
  elif mode==2:e=.297*c+.017*b+.94*tail+.024*abs(v)+.054*max(0,g-2)
  elif mode==3:e=.073*c+.01*b+1.2*tail+.075*abs(off-2.1)-.04*min(3,g)
  else:e=tail+.073*abs(off-2.18)+.038*abs(v)-.04*min(3,g)+.04*max(0,level(z)+1.85-y)
  ok=y>level(z)+1.27 and .43<off<3.08 and w<-11.26
  # Select for prompt arrival at a gate beyond the hoop. Discourage the early
  # speed trough on the shelf at z=624 by scoring the lowest forward velocity.
  slow=max((q['velocity'][2]for _,q,*_ in r['trace'] if q and 612<q['position'][2]<630),default=-13.)
  outside=max(0,abs(off)-2.59)
  sink=max(0,level(z)+1.21-y)
  if mode==0:e=.36*a+.185*b+.51*tail+.18*(slow+13)+.153*max(0,w+13.16)+.053*(z-613.)
  elif mode<=2:e=.054*a+.086*b+.095*c+.53*tail+.147*(z-614)+.179*(w+14.4)+.193*(slow+13)+.036*abs(v)+.074*max(0,-3.21-g)
  else:e=.282*(z-601.2)+.19*(w+14.6)+.089*abs(off-1.8)+.042*abs(v)+.04*max(0,-2.63-g)+.047*max(0,g-3.1)+.029*max(slow+13,0.)
  e+=.59*outside+2.22*sink+.149*max(0,-.32-off)
  if y<level(z)-2.5:e+=13
  brief=lambda k:[round(v,3)for v in k['position']+k['velocity']]
  return e-(5.15 if ok else 0),ok,pose(r),t,brief(k),h,brief(q),j,brief(m),r['energy']
 if mode==0:
  n=len(pool);ref=get('high26a')
  for _ in range(155):
   q=rng.choice(pool[:n]).copy();i=rng.randrange(st,min(end-37,st+99));d=11104-eta+rng.randrange(-48,31)
   q[i:end]=ref[i+d:end+d];pool.append(q)
 tune(p,pool,tag,end,score,n0=637,n=199,gens=gens,keep=68,trace=max(st,eta-68),stride=4,allowed=(8,8,8,8,8,8,9,9,10,10,9,10,1,2,5,6),nudge=27)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
