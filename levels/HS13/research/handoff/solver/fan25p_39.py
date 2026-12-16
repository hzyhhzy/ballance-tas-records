"""Cuts the corner at the last sector two fan and measures progress into the upper rails."""
from launch21 import *
def run(seed,tag,st,pr,eta,mode=0,gens=21,side=1,adv=0):
 st,eta,mode,gens,side,adv=map(int,(st,eta,mode,gens,side,adv))
 end=eta+[100,190,317,421,509,530,606,673,763][mode]-adv
 p=Probe(st,seed,nt);pool=parents(seed,pr,st)
 if mode<4:
  ref=get('record38Jet')
  for j in range(234):
   x=rng.choice(pool[:12]).copy()
   a=rng.randint(st,min(end-3,max(st+1,eta+75)));b=min(end,a+rng.randint(36,187))
   dt=10175-eta+rng.randint(-47,47)
   if j%3:x[a:end]=ref[a+dt:end+dt]
   else:
    x[a:b]=[rng.choice((8,8,9,9,10,10,1,5,4)if a<eta else (8,10,9))]*(b-a);x[b:end]=[rng.choice((8,8,10,9))]*(end-b)
   pool.append(x)
 def score(r):
  if r['lives']!=4 or not r.get('ball'):return
  a,b,c,u,h,w=pose(r);tr=r['trace']
  if r['energy']<2510 and st>eta+20:return
  d,i,k=nearest(tr,P25)
  if not k:return
  ok=touched(r,P25)if st<eta-10 else r['energy']>2510
  x,y,z,v,g,j=k['position']+k['velocity']
  if not ok:return 18+d+.091*(z-670.3)+.02*(i-eta)+.024*(c-673)+.09*max(0,-154-b),False,pose(r),i,round(d,3),r['energy']
  if mode<=1:
   gap=.278*abs(a+723.97-side*(.0 if mode==0 else 1.45))+.084*abs(u-1.08*side)+.18*max(0,7.91-h)+1.38*max(0,(-142.45 if mode==0 else -138.19)-b)+.112*max(0,b+134)
   e=.244*(c-670)+.156*max(0,w+11.53)+gap+.01*(i-eta)
   good=h>1.9 and abs(a+724)<3.6 and w<-5.7
  else:
   dest=[0,0,(-137.32,663.85,4.3,.63,-8.45),(-145.02,646.45,3.41,-.48,-6.7),(-149.96,634.43,2.56,-5.4,-3.5),(-150.4,632.12,1.47,-4.6,-2),(-151.74,624.85,-1.95,-2.7,-1.8),(-151.75,617.4,-1.8,-1.,-.85),(-152.34,606,-1.9,-1.,-.85)][mode]
   y0,z0,x0,u0,h0=dest
   dist=(a+724)*side
   over=max(0,abs(dist-x0)-1.86);low=max(0,y0-b-1.05);hi=max(0,b-y0-2.4)
   e=.13*(c-z0)+.086*(w+14.25)+.11*abs(dist-x0)+.57*over+1.15*low+.123*hi+.055*abs(u*side-u0)+.025*abs(h-h0)
   if mode>=4:e+=.82*max(0,-152.81-b)+.13*max(0,w+12.9)+.07*abs(dist-x0)
   good=abs(dist-x0)<1.71 and b>=y0-1.53 and w<-10.2
  return e-24,good,pose(r),i,round(d,3),r['energy'],[round(t,2)for t in k['position']+k['velocity']]
 tune(p,pool,tag,end,score,n0=503,n=156,gens=gens,keep=61,trace=st if st>eta-97 else eta-96,stride=7 if mode<4 else 11,allowed=(1,1,5,5,9,8,8,8,9,10,10,9,4,2)if mode==0 else (8,8,8,8,8,8,9,9,10,10,1,2,5,6),nudge=31 if mode<4 else 25)
 p.close()
if __name__=='__main__':run(*sys.argv[1:])
