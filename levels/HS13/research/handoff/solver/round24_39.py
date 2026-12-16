"""Small changes before the rim can affect the impulse at P24. Optimize the real pickup and the exit several hundred frames later."""
from launch21 import *
def run(seed,tag,st,pr,mode=0,gens=28,T=104,profile=0):
 st,mode,gens,T,profile=map(int,(st,mode,gens,T,profile))
 A=[(9838,-842.96,-130.19,688.74,9.89,.92,-.94),(9860,-841.2,-130.27,688.35,11.68,2.94,-1.73),(9900,-837.51,-130.33,687.09,12.64,-3.05,-5.72),(9960,-831.51,-131.96,685.06,13.54,-6.44,-6.97),(10008,-826.52,-134.87,682.06,13.86,-9.36,-8.98),(10086,-817.87,-138.51,677.32,15.55,-.64,-4.54),(10276,-796.93,-136.52,675.94,14.3,.44,1.73),(10576,-763.41,-141.69,676.74,14.36,5.05,-5.06),(10846,-733.3,-146.32,667.87,15.17,-6.03,2.77)]
 tm,X,Y,Z,U,G,V=A[mode];end=tm-T;p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball')or r['lives']!=4 or r['energy']<2310:return
  x,y,z,u,g,w=pose(r)
  dx=x-X
  dz=z-Z-V/U*max(-1.75,min(1.75,dx))
  dy=y-Y-G/U*max(-2.2,min(2.2,dx))
  if mode<2:
   c=-.296*dx-.213*(u-U)+.32*abs(dz)+.11*abs(dy)+.031*abs(w-V)+.022*abs(g-G)+.42*max(0,u*-1+8.2)+2.3*max(0,abs(dz)-.85)
   projection=z+.129*w
   c+=.51*max(0,projection-688.77)+.21*max(0,688.0-projection)
   if profile==1:c+=.304*abs(dz-.24)-.06*g-.048*w
   if profile==2:c-=.23*u+.17*dx
   return c,abs(dz)<.91 and u>U-.5 and abs(dy)<1.2,pose(r),r['energy']
  got=r['energy']>=2420
  if mode<=4:
   d,i,k=nearest(r['trace'],P24)
   if not k:return
   got=got and d<3.16
  else:d=0;i=0
  speed=-.335*dx-.207*(u-U)+.229*max(0,U-u-1.05)
  lane=.111*abs(dz)+.118*abs(dy)+.037*abs(w-V)+.017*abs(g-G)+.38*max(0,abs(dz)-1.49)+.46*max(0,abs(dy)-1.31)
  if mode<5:
   if not got:
    c=2.7*max(0,d-2.97)+.21*lane+.14*speed-.036*(u-U)
    return c,False,pose(r),i,round(d,6),r['energy']
   speed+=.039*abs(d-2.78)+.006*(i+T-9856)
   if profile!=2:lane+=.086*abs(dz)+.058*abs(w-V)
  elif not got:return
  if mode==5:lane+=.072*abs(g-G)+.044*abs(w-V)+.077*abs(dz)
  if mode==8:lane+=.131*abs(dz)+.05*abs(w-V)+.112*abs(dy)
  c=speed+lane
  return c-30.,abs(dz)<2.3 and u>U-2.06 and abs(dy)<2.1,pose(r),i,round(d,6),r['energy']
 for j in range(171):
  q=rng.choice(pool[:16]).copy()
  for h in range(1+rng.randrange(4)):
   a=rng.randrange(st,end,2);b=min(end,a+rng.choice([2,4,6,12,18,24,38,56,88,126]))
   if a<9780-T:D=(1,1,9,9,5,6,4,8)
   else:D=(1,1,1,1,1,9,9,9,9,5,5,5,8)
   q[a:b]=[rng.choice(D)]*(b-a)
  pool.append(q)
 tune(p,pool,tag,end,score,n0=723,n=222,gens=gens,keep=76,goal=9999,trace=max(st,9736-T)if 2<=mode<=4 else end+1,stride=3,allowed=(9,9,9,1,1,1,1,1,1,5,5,8,4,6,10,2,0)if mode<4 else(9,9,9,1,1,1,1,1,1,5,5,5),nudge=33)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
