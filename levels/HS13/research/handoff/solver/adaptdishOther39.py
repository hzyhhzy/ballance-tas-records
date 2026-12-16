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
  def skim(v):
   i,x,y,z,u,g,w,s=v
   return .52*abs(z-19.)+.56*abs(y+56.56)+.47*abs(x-3.86)+.13*abs(u+.24)+.115*abs(g+1.25)+.26*max(0,13.7+w)+.012*(i-7402.)
  def fly(v):
   i,x,y,z,u,g,w,s=v
   return .48*abs(z-11.5)+.69*abs(y+56.02)+.41*abs(x-2.92)+.138*abs(u+3.19)+.165*abs(g-1.72)+.212*max(0,w+13.19)+.01*(i-7474.)
  def ht(v):
   i,x,y,z,u,g,w,s=v
   return .546*abs(z-4.31)+.71*abs(y+56.93)+.62*abs(x+.498)+.209*max(0,9.32+u)+.129*abs(g+4.)+.138*max(0,w+12.64)+.0042*(i-7558)
  j=min(tr,key=skim);k=min(tr,key=fly);r0=min(tr,key=ht)
  if m==0:
   val=.462*abs(x-3.86)+.469*abs(y+56.59)+.172*abs(u+.17)+.13*abs(g+1.45)+.158*(z-18.75)+.27*max(0,w+13.78)+.32*skim(j)
   ok=y>-57.2 and abs(x-3.8)<.6 and z<20.
  elif m==1:
   val=.214*skim(j)+.662*fly(k)+.197*abs(y+56.)+.186*abs(x-2.98)+.158*(z-11.6)+.12*abs(u+3.84)+.101*abs(g-1.4)+.11*max(0,w+13.2)
   ok=abs(y+56)<.47 and abs(x-2.82)<.69 and w<-12
  elif m==2:
   val=.232*fly(k)+.717*ht(r0)+.111*abs(x+.18)+.279*abs(y+56.72)+.107*max(0,12+w)-.048*g+.084*abs(z-4.06)
   ok=ht(r0)<1.71
  else:
   val=.126*fly(k)+.535*ht(r0)+.682*d+.0013*(h[0]-7590)
   ok=bool(fr)
   if fr:val=-15+.02*(fr[0]-7581)
  j,k=k,r0
  def disp(q):return [round(t,3)for t in q]
  return val,ok,pose(r),round(d,5),disp(h),disp(k),disp(j),disp(fr)if fr else None,r['energy']
 if m<3:
  for t in range(298 if not m else 154):
   q=rng.choice(pool[:min(len(pool),17)]).copy()
   ts=[st]+sorted(max(st,min(end,7377-early+d+rng.randrange(-34,36)))for d in (-172,-100,-54,-8,27,61,82,128,152,175,210))+[end]
   for i,j,ks in zip(ts,ts[1:],[(8,8,9,10),(8,9,8,10),(8,8,9,9,10),(8,9,9,10),(8,9,1,9,8,10),(9,9,8,10,2),(8,8,9,10,10,1,2),(8,8,9,10,10),(8,8,8,10,9),(8,8,9,10),(8,8,9,10),(8,9,8,10)]):
    if j>i:q[i:j]=[rng.choice(ks)]*(j-i)
   pool.append(q)
 tune(p,pool,tag,end,score,n0=733,n=201,gens=gens,keep=70,goal=88,trace=max(st,7362-early if m<2 else 7440-early),stride=3 if m<2 else 2,allowed=(8,8,8,8,8,8,9,9,9,10,10,10,1,2,4,6,5,0),nudge=52 if m<2 else 24)
 p.close()
if __name__=='__main__':approach(*sys.argv[1:])
