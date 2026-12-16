"""Test an approach to CP1 through the open underside, using only directional key pairs.
Coordinates are offsets from the PC_TwoFlames touch object except for height.
"""
from firsthop import *
C=(-908.45056,-50.804222+1.4948457,848.49567)
def approach(seed,tag,st,pr,m=0,side=0,gens=16,end=0,early=0):
 st,m,side,gens,end,early=map(int,(st,m,side,gens,end,early))
 end=end or [7482,7536,7610,7664,7714,7750][m]-early
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 def score(r):
  if not r.get('ball') or r['lives']!=3 or r['energy']<1602:return
  a,y,b,u,g,w=pose(r);x=a-C[0];z=b-C[2]
  tr=[(i,k['position'][0]-C[0],k['position'][1],k['position'][2]-C[2],*k['velocity'],s)for i,k,s,*_ in r['trace']if k]
  if not tr:return
  def leave(q):
   i,x,y,z,u,g,w,s=q
   return .19*abs(x-3.2*side)+.53*abs(z-11.)+.74*abs(y+57.7)+.045*abs(u+5*side)+.119*abs(g-5.2)+.165*max(0,13.8+w)+.011*(i-7473)
  def mouth(q):
   i,x,y,z,u,g,w,s=q
   return .125*abs(x-1.66*side)+.65*abs(z-5.)+.865*abs(y+56.68)+.048*abs(u+5*side)+.165*abs(g-4.19)+.177*max(0,13.6+w)+.012*(i-7532)
  def low(q):
   i,x,y,z,u,g,w,s=q
   return math.hypot(x,y-C[1],z)+max(0,y+52.)*6.
  j=min(tr,key=leave);k=min(tr,key=mouth);h=min(tr,key=low)
  a0,a1,d=leave(j),mouth(k),low(h)
  fr=next((v for v in tr if v[-1]>=2 and v[2]<-51.),None)
  def pre(q):
   i,x,y,z,u,g,w,s=q
   return .241*abs(z-4.25)+.481*abs(y+56.932)+.581*abs(x+.127+.354*side)+.221*max(0,10.33+u*side)+.059*abs(g+5.72)+.085*max(0,12.77+w)+.0027*(i-7550)
  def up(q):
   i,x,y,z,u,g,w,s=q
   return .133*abs(z-4.02)+.182*abs(y+56.79)+.219*abs(x+.365*side+.128)+.017*abs(u-.22*side)-.198*min(8.,g)+.029*max(0,w+13.28)+.00061*(i-7550)
  j=min(tr,key=pre);k=min(tr,key=up)
  a0,a1=pre(j),up(k)
  cost=.002*max(0,w+12.9)+.00023*(h[0]-7580)+.013*max(0,-59.8-y)
  if m==0:val=a0+.46*a1+.076*min(18.,d)
  if m==1:val=.5*a0+.89*a1+.46*d
  if m==2:val=.06*a0+.39*a1+.83*d+.05*cost
  if m==3:val=.046*a1+d+cost
  if m>=4:val=d+cost*(2.3 if m==5 else .32)
  ok=bool(fr)
  if fr:
   val=-12+.021*(fr[0]-7580)+.22*(z+1.85)+.092*(w+14)+.036*abs(u+.93*x)+.054*abs(x+.08)+.25*max(0,-58.8-y)+.17*max(0,y+56.4)
  def disp(q):return [round(t,3)for t in q]
  return val,ok,pose(r),round(d,5),disp(h),disp(k),disp(j),disp(fr)if fr else None,r['energy']
 if m<2:
  for t in range(298 if not m else 154):
   q=rng.choice(pool[:min(len(pool),17)]).copy()
   ts=[st]+sorted(max(st,min(end,7377-early+d+rng.randrange(-34,36)))for d in (-172,-100,-54,-8,27,61,82,128,152,175,210))+[end]
   for i,j,ks in zip(ts,ts[1:],[(8,8,9,10),(8,9,8,10),(8,8,9,9,10),(8,9,9,10),(8,9,1,9,8,10),(9,9,8,10,2),(8,8,9,10,10,1,2),(8,8,9,10,10),(8,8,8,10,9),(8,8,9,10),(8,8,9,10),(8,9,8,10)]):
    if j>i:q[i:j]=[rng.choice(ks)]*(j-i)
   pool.append(q)
 tune(p,pool,tag,end,score,n0=733,n=201,gens=gens,keep=70,goal=88,trace=max(st,7500-early),stride=3 if m==0 else 2,allowed=(8,8,8,8,8,8,9,9,9,10,10,10,1,2,4,6,5,0),nudge=33 if m<2 else 18)
 p.close()
if __name__=='__main__':approach(*sys.argv[1:])
